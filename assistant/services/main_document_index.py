import csv
import logging
from dataclasses import dataclass
from pathlib import Path


logger = logging.getLogger(__name__)


class MainIndexError(Exception):
    pass


@dataclass(frozen=True)
class MainDocumentOccurrence:
    reference: str
    niveau: str
    sequence: str
    cle_sequence: str
    utilisation: str
    masquee: bool


class MainDocumentIndex:
    def __init__(self, path: Path | None):
        self.path = path
        self._signature: tuple[int, int, int, int] | None = None
        self._entries: dict[tuple[str, str], list[MainDocumentOccurrence]] = {}
        self._last_error: str | None = None

    def read(self) -> dict[tuple[str, str], list[MainDocumentOccurrence]]:
        try:
            if self.path is None:
                raise ValueError("Le dossier LaTeX n'est pas configuré.")
            stat = self.path.stat()
            main_source = self.path.with_name("main.tex")
            if main_source.stat().st_mtime_ns > stat.st_mtime_ns:
                raise ValueError("main.tex est plus récent que son index.")
            signature = (stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size, stat.st_ino)
            if signature == self._signature:
                return self._entries

            entries: dict[tuple[str, str], list[MainDocumentOccurrence]] = {}
            with self.path.open(encoding="utf-8", newline="") as stream:
                reader = csv.DictReader(stream, strict=True)
                required = {
                    "id", "reference", "niveau", "sequence",
                    "cle_sequence", "utilisation", "masquee", "type",
                }
                if reader.fieldnames is None or not required.issubset(reader.fieldnames):
                    raise ValueError("En-tête CSV incomplet.")
                for row in reader:
                    if (
                        None in row
                        or any(not row.get(field) for field in required)
                        or row["type"] not in {"exercice", "activite"}
                        or (row["type"] == "exercice" and row["utilisation"] not in {"feuille", "evaluation"})
                        or (row["type"] == "activite" and row["utilisation"] != "activite")
                        or row["masquee"] not in {"0", "1"}
                        or not row["sequence"].isdigit()
                        or (
                            row["type"] == "exercice"
                            and not (
                                row["reference"] == row["id"]
                                or row["reference"].startswith(row["id"] + "-")
                            )
                        )
                        or (row["type"] == "activite" and row["reference"] != row["id"])
                    ):
                        raise ValueError(f"Ligne CSV invalide : {reader.line_num}.")
                    occurrence = MainDocumentOccurrence(
                        reference=row["reference"],
                        niveau=row["niveau"],
                        sequence=row["sequence"],
                        cle_sequence=row["cle_sequence"],
                        utilisation=row["utilisation"],
                        masquee=row["masquee"] == "1",
                    )
                    entries.setdefault((row["type"], row["id"]), []).append(occurrence)

            stat = self.path.stat()
            if (stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size, stat.st_ino) != signature:
                raise ValueError("L'index est en cours de modification ; réessayez.")
            if main_source.stat().st_mtime_ns > stat.st_mtime_ns:
                raise ValueError("main.tex est plus récent que son index.")
        except (OSError, UnicodeError, csv.Error, ValueError) as error:
            self._signature = None
            self._entries = {}
            message = (
                f"Index des documents de main indisponible : {error} "
                "Compilez main.tex puis réessayez."
            )
            if message != self._last_error:
                logger.warning(message)
                self._last_error = message
            raise MainIndexError(message) from error

        self._signature = signature
        self._entries = entries
        self._last_error = None
        return entries

    @staticmethod
    def key(document_type: str, document_id: str) -> tuple[str, str]:
        if document_type == "exercice":
            document_id = document_id.split("-", 1)[0]
        return document_type, document_id

    def occurrences(self, document_type: str, document_id: str) -> list[MainDocumentOccurrence]:
        return self.read().get(self.key(document_type, document_id), [])
