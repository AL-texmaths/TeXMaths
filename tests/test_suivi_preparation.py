import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from src.suivi_preparation import STATUSES, TASKS, Store, create_server


class SuiviPreparationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.progressions = root / "progressions"
        self.progressions.mkdir()
        self.source = self.progressions / "progression.json"
        self.path = root / "suivi.json"
        self.store = Store(self.progressions, self.path)
        self.write_progression(["Fractions", "Angles"])

    def write_progression(self, titles):
        self.source.write_text(json.dumps([
            {"text": "6e", "children": [{"text": title} for title in titles]}
        ]), encoding="utf-8")

    def test_synchronisation_conserve_les_etats_et_les_chapitres_absents(self):
        initial = self.store.snapshot()
        self.assertEqual(len(initial["chapitres"]), 2)
        self.assertEqual(len(initial["taches"]), 9)
        identity = ["progression.json", "6e", "Fractions"]
        self.store.update(identity, "cours", "en_cours")
        self.write_progression(["Angles", "Géométrie"])
        snapshot = self.store.snapshot()
        by_title = {item["titre"]: item for item in snapshot["chapitres"]}
        self.assertTrue(by_title["Fractions"]["absent"])
        self.assertEqual(by_title["Fractions"]["taches"]["cours"], "en_cours")
        self.assertFalse(by_title["Géométrie"]["absent"])
        self.assertTrue(all(value == "a_faire" for value in by_title["Géométrie"]["taches"].values()))
        self.write_progression(["Fractions"])
        returned = self.store.snapshot()["chapitres"][0]
        self.assertFalse(returned["absent"])
        self.assertEqual(returned["taches"]["cours"], "en_cours")

    def test_invalide_ou_progression_endommagee_ne_modifie_pas_le_suivi(self):
        self.store.snapshot()
        original = self.path.read_bytes()
        with self.assertRaises(ValueError):
            self.store.update(["progression.json", "6e", "Fractions"], "cours", "termine")
        self.write_progression(["Fractions", "Fractions"])
        with self.assertRaises(ValueError):
            self.store.snapshot()
        self.assertEqual(self.path.read_bytes(), original)
        self.source.write_text("{", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.store.snapshot()
        self.assertEqual(self.path.read_bytes(), original)

    def test_liste_les_fichiers_vides_et_ceux_des_chapitres_absents(self):
        self.store.snapshot()
        self.source.unlink()
        (self.progressions / "vide.json").write_text("[]", encoding="utf-8")
        snapshot = self.store.snapshot()
        self.assertEqual(snapshot["fichiers"], ["progression.json", "vide.json"])
        self.assertTrue(all(chapter["absent"] for chapter in snapshot["chapitres"]))

    def test_api_persiste_et_refuse_les_requetes_sans_jeton(self):
        server = create_server(self.store, 0)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        with urlopen(url + "/") as response:
            html = response.read().decode()
        token = html.split('const token = "')[1].split('"')[0]
        payload = json.dumps({
            "chapitre": ["progression.json", "6e", "Fractions"],
            "tache": "cours",
            "etat": STATUSES[-1],
        }).encode()
        with self.assertRaises(HTTPError) as rejected:
            urlopen(Request(url + "/api/suivi", data=payload))
        self.assertEqual(rejected.exception.code, 403)
        rejected.exception.close()
        request = Request(url + "/api/suivi", data=payload, headers={"X-Suivi-Token": token})
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["chapitres"][0]["taches"]["cours"], "realise")
        self.assertEqual(json.loads(self.path.read_text())["chapitres"][0]["taches"]["cours"], "realise")
        self.assertEqual(len(TASKS), 9)


if __name__ == "__main__":
    unittest.main()
