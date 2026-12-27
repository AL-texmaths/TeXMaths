import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from src.suivi_preparation import Config, STATUSES, TASKS, Store, create_server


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
        self.assertIn("remediation", initial["taches"])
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

    def test_selection_persistante_sans_perdre_les_etats(self):
        identity = ["progression.json", "6e", "Fractions"]
        self.store.update(identity, "cours", "en_cours")
        self.store.update_filters(["progression.json"])
        restored = Store(self.progressions, self.path).snapshot()
        self.assertEqual(restored["fichiers_masques"], ["progression.json"])
        self.assertEqual(restored["chapitres"][0]["taches"]["cours"], "en_cours")
        self.store.update(identity, "cours", "realise")
        self.assertEqual(self.store.snapshot()["fichiers_masques"], ["progression.json"])
        with self.assertRaises(ValueError):
            self.store.update_filters([42])
        self.assertEqual(self.store.snapshot()["fichiers_masques"], ["progression.json"])

    def test_pliage_persistant_individuel_et_global(self):
        identity = ["progression.json", "6e", "Fractions"]
        self.store.update_expanded(identity, False)
        restored = Store(self.progressions, self.path).snapshot()
        self.assertFalse(restored["chapitres"][0]["ouvert"])
        self.assertNotIn("ouvert", restored["chapitres"][1])
        self.store.update_filters(["progression.json"])
        self.store.update_expanded(None, True)
        self.assertTrue(all(c["ouvert"] for c in Store(self.progressions, self.path).snapshot()["chapitres"]))
        self.store.update_expanded(identity, False)
        self.write_progression(["Angles"])
        absent = Store(self.progressions, self.path).snapshot()["chapitres"][1]
        self.assertTrue(absent["absent"])
        self.assertFalse(absent["ouvert"])
        original = self.path.read_bytes()
        for chapter, opened in [(identity, "false"), (["inconnu", "6e", "Fractions"], True)]:
            with self.assertRaises(ValueError):
                self.store.update_expanded(chapter, opened)
        self.assertEqual(self.path.read_bytes(), original)

    def test_chapitre_termine_replie_sauf_reouverture_explicite(self):
        identity = ["progression.json", "6e", "Fractions"]
        self.store.update_expanded(identity, True)
        for task in TASKS:
            self.store.update(identity, task, "realise")
        self.assertFalse(Store(self.progressions, self.path).snapshot()["chapitres"][0]["ouvert"])
        self.store.update_expanded(identity, True)
        self.store.update(identity, "cours", "realise")
        self.assertTrue(Store(self.progressions, self.path).snapshot()["chapitres"][0]["ouvert"])

    def test_migration_remediation_conserve_les_etats(self):
        self.store.update(["progression.json", "6e", "Fractions"], "cours", "realise")
        self.store.update_filters(["progression.json"])
        original = json.loads(self.path.read_text(encoding="utf-8"))
        for chapter in original["chapitres"]:
            chapter["taches"].pop("remediation")
        self.path.write_text(json.dumps(original), encoding="utf-8")
        migrated = Store(self.progressions, self.path).snapshot()
        self.assertEqual(migrated["chapitres"][0]["taches"]["cours"], "realise")
        self.assertTrue(all(c["taches"]["remediation"] == "a_faire" for c in migrated["chapitres"]))
        self.assertEqual(migrated["fichiers_masques"], ["progression.json"])
        self.assertEqual(json.loads(self.path.read_text())["chapitres"][0]["taches"]["remediation"], "a_faire")

    def test_configuration_et_ouverture(self):
        config = Config(self.path.with_name("config.json"))
        self.assertEqual(config.read(), {"ouverture": "navigateur"})
        config.update({"ouverture": "manuel"})
        self.assertEqual(Config(config.path).read(), {"ouverture": "manuel"})
        with self.assertRaises(ValueError):
            config.update({"ouverture": "inconnu"})
        self.assertEqual(config.read(), {"ouverture": "manuel"})
        with patch("src.suivi_preparation.Config", return_value=config), \
             patch("src.suivi_preparation.create_server") as create, \
             patch("src.suivi_preparation.webbrowser.open") as browser:
            create.return_value.server_port = 8765
            from src.suivi_preparation import main
            main()
            browser.assert_not_called()
            config.update({"ouverture": "navigateur"})
            browser.return_value = True
            main()
            browser.assert_called_once_with("http://127.0.0.1:8765/")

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
        filters = json.dumps({"fichiers_masques": ["progression.json"]}).encode()
        request = Request(url + "/api/filtres", data=filters, headers={"X-Suivi-Token": token})
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["fichiers_masques"], ["progression.json"])
        self.assertEqual(Store(self.progressions, self.path).snapshot()["fichiers_masques"], ["progression.json"])
        invalid = json.dumps({"fichiers_masques": [42]}).encode()
        request = Request(url + "/api/filtres", data=invalid, headers={"X-Suivi-Token": token})
        with self.assertRaises(HTTPError) as rejected:
            urlopen(request)
        self.assertEqual(rejected.exception.code, 400)
        rejected.exception.close()
        self.assertEqual(self.store.snapshot()["fichiers_masques"], ["progression.json"])
        folding = json.dumps({"chapitre": ["progression.json", "6e", "Fractions"], "ouvert": False}).encode()
        with self.assertRaises(HTTPError) as rejected:
            urlopen(Request(url + "/api/pliage", data=folding))
        self.assertEqual(rejected.exception.code, 403)
        rejected.exception.close()
        request = Request(url + "/api/pliage", data=folding, headers={"X-Suivi-Token": token})
        with urlopen(request) as response:
            self.assertFalse(json.load(response)["chapitres"][0]["ouvert"])
        self.assertFalse(Store(self.progressions, self.path).snapshot()["chapitres"][0]["ouvert"])
        config_payload = json.dumps({"ouverture": "manuel"}).encode()
        with self.assertRaises(HTTPError) as rejected:
            urlopen(Request(url + "/api/config", data=config_payload))
        self.assertEqual(rejected.exception.code, 403)
        rejected.exception.close()
        request = Request(url + "/api/config", data=config_payload, headers={"X-Suivi-Token": token})
        with urlopen(request) as response:
            self.assertEqual(json.load(response), {"ouverture": "manuel"})
        with urlopen(url + "/api/config") as response:
            self.assertEqual(json.load(response), {"ouverture": "manuel"})


if __name__ == "__main__":
    unittest.main()
