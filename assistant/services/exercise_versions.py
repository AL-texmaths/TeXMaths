import re
import string
from pathlib import Path


def exercise_versions(tex: Path) -> list[Path]:
    match = re.fullmatch(r"exercice-(.+)-data\.tex", tex.name)
    if match is None:
        return []
    return [
        path
        for letter in string.ascii_lowercase
        if (path := tex.with_name(f"exercice-{match.group(1)}-{letter}.tex")).is_file()
    ]
