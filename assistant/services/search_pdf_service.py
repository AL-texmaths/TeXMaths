import re
from datetime import datetime

from assistant.models.search_filters import SearchFilters
from assistant.services.main_document_index import MainDocumentIndex, MainIndexError
from assistant.services.exercise_versions import exercise_versions

class SearchPDFService:

    def __init__(self, pedago_data_service, main_index: MainDocumentIndex | None = None):
        self.pedago_data_service = pedago_data_service
        self.main_index = main_index

    def search(
            self,
            filters: SearchFilters,
        ):
            if not filters.pattern:
                return []
            try:
                regex = re.compile(filters.pattern, re.IGNORECASE)
            except re.error:
                return []
            if not filters.active_prefixes or not filters.active_fields:
                return []

            main_entries = None
            if filters.main_presence != "all":
                if self.main_index is None:
                    raise MainIndexError("Index des documents de main non configuré.")
                main_entries = self.main_index.read()
            
            matching_items = []

            for key, pedadoc_obj in self.pedago_data_service.data.items():
                _type = pedadoc_obj.type

                if _type not in filters.active_prefixes:
                    continue
                if main_entries is not None:
                    if _type not in {"exercice", "activite"}:
                        continue
                    if _type == "exercice":
                        versions = exercise_versions(pedadoc_obj.tex)
                        if not any(
                            (MainDocumentIndex.key(_type, f"{pedadoc_obj.id}-{path.stem[-1]}") in main_entries)
                            == (filters.main_presence == "included")
                            for path in versions
                        ):
                            continue
                    else:
                        present = MainDocumentIndex.key(_type, pedadoc_obj.id) in main_entries
                        if present != (filters.main_presence == "included"):
                            continue

                # Filtre champs vides
                # skip = False

                # for field in filters.empty_fields:
                #     value = getattr(pedadoc_obj, field, "")

                #     if value not in ["", None, []]:
                #         skip = True
                #         break
                # if skip:
                #     continue

                # Rassembler les parties recherchables selon les champs actifs
                searchable_parts = []
                for field in filters.active_fields:
                    value = getattr(pedadoc_obj, field, "")
                    if isinstance(value, list):
                        searchable_parts.extend(str(v) for v in value)
                    else:
                        searchable_parts.append(str(value))

                if regex.search(" ".join(searchable_parts)):
                    matching_items.append((key, pedadoc_obj))
                
            if filters.sort_mode == 0:
                # Tri par ordre alphabétique
                matching_items.sort(key=lambda x: x[0].lower())  # Tri par nom
            elif filters.sort_mode == 1:
                # Tri par date de modification du fichier PDF
                matching_items.sort(key=lambda x: x[1].get_pdf_modification_date() or datetime.min, reverse=True)

            return matching_items