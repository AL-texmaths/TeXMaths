"""Serveur local du suivi de préparation des chapitres."""

import json
import os
import secrets
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TASKS = {
    "recenser": "Recenser 20 à 30 exercices intéressants dans les manuels",
    "recopier": "Recopier les exercices manquants dans la base",
    "controle": "Choisir une dizaine d’exercices pour le contrôle",
    "configuration": "Renseigner les compétences évaluées dans le YAML du contrôle",
    "fiches": "Créer une fiche d’exercices pour chaque sur-compétence",
    "connaissances": "Lister les connaissances nécessaires",
    "enonces": "Vérifier la présence des énoncés TeX",
    "cours": "Rédiger le cours et ses procédures",
    "activites": "Choisir une activité d’introduction pour chaque connaissance ou procédure",
}
STATUSES = ("a_faire", "en_cours", "realise")


def load_chapters(directory):
    if not directory.is_dir():
        raise ValueError(f"Dossier des progressions introuvable : {directory}")
    files = sorted(directory.glob("*.json"))
    if not files:
        raise ValueError(f"Aucune progression JSON dans {directory}")
    chapters = []
    seen = set()
    for path in files:
        levels = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(levels, list):
            raise ValueError(f"Progression invalide : {path}")
        for level in levels:
            if not isinstance(level, dict) or not isinstance(level.get("text"), str) or not isinstance(level.get("children"), list):
                raise ValueError(f"Niveau invalide dans {path}")
            for chapter in level["children"]:
                if not isinstance(chapter, dict) or not isinstance(chapter.get("text"), str):
                    raise ValueError(f"Chapitre invalide dans {path}")
                identity = (path.name, level["text"], chapter["text"])
                if identity in seen:
                    raise ValueError(f"Chapitre en double dans {path} : {identity[1:]}")
                seen.add(identity)
                chapters.append(identity)
    return chapters


class Store:
    def __init__(self, progressions, path):
        self.progressions = Path(progressions)
        self.path = Path(path)
        self.lock = threading.Lock()

    def _read(self):
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("chapitres"), list):
            raise ValueError(f"Fichier de suivi invalide : {self.path}")
        chapters = data["chapitres"]
        identities = set()
        for chapter in chapters:
            if not isinstance(chapter, dict) or not all(isinstance(chapter.get(k), str) for k in ("source", "niveau", "titre")):
                raise ValueError(f"Chapitre invalide dans {self.path}")
            identity = (chapter["source"], chapter["niveau"], chapter["titre"])
            tasks = chapter.get("taches")
            if identity in identities or not isinstance(tasks, dict) or set(tasks) != set(TASKS) or any(value not in STATUSES for value in tasks.values()):
                raise ValueError(f"États invalides ou chapitre en double dans {self.path} : {identity}")
            identities.add(identity)
        return chapters

    def _write(self, chapters):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as handle:
                temp_path = Path(handle.name)
                json.dump({"version": 1, "chapitres": chapters}, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
            os.replace(temp_path, self.path)
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()

    def _sync(self):
        current = load_chapters(self.progressions)
        stored = self._read()
        by_identity = {(c["source"], c["niveau"], c["titre"]): c for c in stored}
        result = []
        for source, level, title in current:
            identity = (source, level, title)
            chapter = by_identity.pop(identity, None)
            if chapter is None:
                chapter = {"source": source, "niveau": level, "titre": title,
                           "taches": {task: "a_faire" for task in TASKS}}
            result.append(chapter)
        result.extend(by_identity.values())
        return result, set(current)

    def snapshot(self):
        with self.lock:
            chapters, current = self._sync()
            self._write(chapters)
            return self._response(chapters, current)

    def update(self, identity, task, status):
        if not isinstance(identity, list) or len(identity) != 3 or not all(isinstance(item, str) for item in identity):
            raise ValueError("Identité de chapitre invalide")
        if task not in TASKS or status not in STATUSES:
            raise ValueError("Tâche ou état invalide")
        with self.lock:
            chapters, current = self._sync()
            for chapter in chapters:
                if (chapter["source"], chapter["niveau"], chapter["titre"]) == tuple(identity):
                    chapter["taches"][task] = status
                    self._write(chapters)
                    return self._response(chapters, current)
            raise ValueError("Chapitre introuvable")

    def _response(self, chapters, current):
        return {
            "taches": TASKS,
            "fichiers": sorted(
                {path.name for path in self.progressions.glob("*.json")}
                | {chapter["source"] for chapter in chapters}
            ),
            "chapitres": [
                {**chapter, "absent": (chapter["source"], chapter["niveau"], chapter["titre"]) not in current}
                for chapter in chapters
            ],
        }


def create_server(store, port=8765):
    token = secrets.token_urlsafe(32)
    html = (Path(__file__).with_name("suivi_preparation.html").read_text(encoding="utf-8")
            .replace("__TOKEN__", token).encode("utf-8"))

    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, body, content_type="application/json; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def json_response(self, status, data):
            self.respond(status, json.dumps(data, ensure_ascii=False).encode("utf-8"))

        def do_GET(self):
            if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                self.json_response(403, {"erreur": "Accès refusé"})
                return
            if self.path == "/":
                self.respond(200, html, "text/html; charset=utf-8")
            elif self.path == "/api/suivi":
                try:
                    self.json_response(200, store.snapshot())
                except (OSError, ValueError) as exc:
                    self.json_response(500, {"erreur": str(exc)})
            else:
                self.json_response(404, {"erreur": "Page introuvable"})

        def do_POST(self):
            if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                self.json_response(403, {"erreur": "Accès refusé"})
                return
            if self.path != "/api/suivi":
                self.json_response(404, {"erreur": "Page introuvable"})
                return
            if not secrets.compare_digest(self.headers.get("X-Suivi-Token", ""), token):
                self.json_response(403, {"erreur": "Accès refusé"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 8192:
                    raise ValueError("Taille de requête invalide")
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError("Requête invalide")
                result = store.update(data.get("chapitre"), data.get("tache"), data.get("etat"))
                self.json_response(200, result)
            except (ValueError, TypeError) as exc:
                self.json_response(400, {"erreur": str(exc)})
            except OSError as exc:
                self.json_response(500, {"erreur": str(exc)})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    store = Store(ROOT / "data" / "progressions", ROOT / "data" / "suivi-preparation.json")
    server = create_server(store)
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Suivi disponible sur {url} — Ctrl+C pour arrêter.", flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
