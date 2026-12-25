from dataclasses import dataclass
from typing import Literal

@dataclass
class SearchFilters:
    pattern: str
    active_prefixes: list[str]
    active_fields: list[str]
    sort_mode: int
    main_presence: Literal["all", "included", "excluded"] = "all"