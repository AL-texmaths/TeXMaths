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
    "remediation": "Préparer une séance de remédiation",
}
STATUSES = ("a_faire", "en_cours", "realise")
DEFAULT_CONFIG = {"ouverture": "navigateur"}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temp_path = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


class Config:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()

    def read(self):
        if not self.path.exists():
            return DEFAULT_CONFIG.copy()
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != {"ouverture"} or data["ouverture"] not in ("navigateur", "manuel"):
            raise ValueError(f"Configuration invalide : {self.path}")
        return data

    def update(self, data):
        if not isinstance(data, dict) or set(data) != {"ouverture"} or data["ouverture"] not in ("navigateur", "manuel"):
            raise ValueError("Configuration invalide")
        with self.lock:
            write_json(self.path, data)
        return data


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
            return {"version": 1, "chapitres": []}
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("chapitres"), list):
            raise ValueError(f"Fichier de suivi invalide : {self.path}")
        hidden = data.get("fichiers_masques")
        if hidden is not None and (not isinstance(hidden, list) or not all(isinstance(name, str) for name in hidden) or len(set(hidden)) != len(hidden)):
            raise ValueError(f"Sélection de fichiers invalide dans {self.path}")
        chapters = data["chapitres"]
        identities = set()
        for chapter in chapters:
            if not isinstance(chapter, dict) or not all(isinstance(chapter.get(k), str) for k in ("source", "niveau", "titre")):
                raise ValueError(f"Chapitre invalide dans {self.path}")
            if "ouvert" in chapter and not isinstance(chapter["ouvert"], bool):
                raise ValueError(f"Pliage invalide dans {self.path}")
            identity = (chapter["source"], chapter["niveau"], chapter["titre"])
            tasks = chapter.get("taches")
            if not isinstance(tasks, dict):
                raise ValueError(f"États invalides dans {self.path} : {identity}")
            if set(tasks) == set(TASKS) - {"remediation"}:
                tasks["remediation"] = "a_faire"
            if identity in identities or set(tasks) != set(TASKS) or any(value not in STATUSES for value in tasks.values()):
                raise ValueError(f"États invalides ou chapitre en double dans {self.path} : {identity}")
            identities.add(identity)
        return data

    def _write(self, data):
        write_json(self.path, data)

    def _sync(self):
        current = load_chapters(self.progressions)
        data = self._read()
        stored = data["chapitres"]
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
        data["chapitres"] = result
        return data, set(current)

    def snapshot(self):
        with self.lock:
            data, current = self._sync()
            self._write(data)
            return self._response(data, current)

    def update(self, identity, task, status):
        if not isinstance(identity, list) or len(identity) != 3 or not all(isinstance(item, str) for item in identity):
            raise ValueError("Identité de chapitre invalide")
        if task not in TASKS or status not in STATUSES:
            raise ValueError("Tâche ou état invalide")
        with self.lock:
            data, current = self._sync()
            for chapter in data["chapitres"]:
                if (chapter["source"], chapter["niveau"], chapter["titre"]) == tuple(identity):
                    was_done = all(value == "realise" for value in chapter["taches"].values())
                    chapter["taches"][task] = status
                    if not was_done and all(value == "realise" for value in chapter["taches"].values()):
                        chapter["ouvert"] = False
                    self._write(data)
                    return self._response(data, current)
            raise ValueError("Chapitre introuvable")

    def update_expanded(self, identity, opened):
        if not isinstance(opened, bool):
            raise ValueError("État de pliage invalide")
        if identity is not None and (
            not isinstance(identity, list) or len(identity) != 3
            or not all(isinstance(item, str) for item in identity)
        ):
            raise ValueError("Identité de chapitre invalide")
        with self.lock:
            data, current = self._sync()
            chapters = data["chapitres"]
            if identity is not None:
                chapters = [c for c in chapters if (c["source"], c["niveau"], c["titre"]) == tuple(identity)]
                if not chapters:
                    raise ValueError("Chapitre introuvable")
            for chapter in chapters:
                chapter["ouvert"] = opened
            self._write(data)
            return self._response(data, current)

    def update_filters(self, hidden):
        if not isinstance(hidden, list) or not all(isinstance(name, str) for name in hidden) or len(set(hidden)) != len(hidden):
            raise ValueError("Sélection de fichiers invalide")
        with self.lock:
            data, current = self._sync()
            data["fichiers_masques"] = hidden
            self._write(data)
            return self._response(data, current)

    def _response(self, data, current):
        chapters = data["chapitres"]
        return {
            "taches": TASKS,
            "fichiers_masques": data.get("fichiers_masques"),
            "fichiers": sorted(
                {path.name for path in self.progressions.glob("*.json")}
                | {chapter["source"] for chapter in chapters}
            ),
            "chapitres": [
                {**chapter, "absent": (chapter["source"], chapter["niveau"], chapter["titre"]) not in current}
                for chapter in chapters
            ],
        }


def create_server(store, port=8765, config=None):
    if config is None:
        config = Config(store.path.with_name("suivi-preparation-config.json"))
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
            elif self.path == "/api/config":
                try:
                    self.json_response(200, config.read())
                except (OSError, ValueError) as exc:
                    self.json_response(500, {"erreur": str(exc)})
            else:
                self.json_response(404, {"erreur": "Page introuvable"})

        def do_POST(self):
            if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                self.json_response(403, {"erreur": "Accès refusé"})
                return
            if self.path not in ("/api/suivi", "/api/filtres", "/api/config", "/api/pliage"):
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
                if self.path == "/api/filtres":
                    result = store.update_filters(data.get("fichiers_masques"))
                elif self.path == "/api/pliage":
                    if set(data) != {"chapitre", "ouvert"}:
                        raise ValueError("Requête de pliage invalide")
                    result = store.update_expanded(data["chapitre"], data["ouvert"])
                elif self.path == "/api/config":
                    result = config.update(data)
                else:
                    result = store.update(data.get("chapitre"), data.get("tache"), data.get("etat"))
                self.json_response(200, result)
            except (ValueError, TypeError) as exc:
                self.json_response(400, {"erreur": str(exc)})
            except OSError as exc:
                self.json_response(500, {"erreur": str(exc)})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    store = Store(ROOT / "data" / "progressions", ROOT / "data" / "suivi-preparation.json")
    config = Config(ROOT / "data" / "suivi-preparation-config.json")
    settings = config.read()
    server = create_server(store, config=config)
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Suivi disponible sur {url} — Ctrl+C pour arrêter.", flush=True)
    if settings["ouverture"] == "navigateur" and not webbrowser.open(url):
        print(f"Impossible d'ouvrir le navigateur. Ouvrez {url} manuellement.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
