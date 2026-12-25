import re
from dataclasses import dataclass
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class Enonce:
    path: Path
    category: str
    source: str


class EnonceService:
    def __init__(self, directory: Path):
        self.directory = directory

    def load(self) -> list[Enonce]:
        if not self.directory.is_dir():
            raise FileNotFoundError(f"Dossier des énoncés introuvable : {self.directory}")
        return [
            Enonce(path, path.relative_to(self.directory).parts[0],
                   path.read_text(encoding="utf-8"))
            for path in sorted(self.directory.rglob("*.tex"))
            if len(path.relative_to(self.directory).parts) > 1
        ]

    @staticmethod
    def search(entries: list[Enonce], pattern: str, category: str = "") -> list[Enonce]:
        if not pattern.strip():
            return []
        regex = re.compile(pattern.strip(), re.IGNORECASE)
        return [
            entry for entry in entries
            if (not category or entry.category == category)
            and regex.search(
                f"{entry.category} {entry.path.stem} {' '.join(entry.source.split())}"
            )
        ]


_TOKEN = re.compile(
    r"(?P<math>\$\$[\s\S]*?\$\$|\$(?:\\.|[^$\\])*?\$|"
    r"\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\])"
    r"|(?P<comment>(?<!\\)%[^\n]*)"
    r"|(?P<command>\\[a-zA-Z]+|\\.)"
    r"|(?P<brace>[{}])"
    r"|(?P<text>[^\\${}%]+|[$%])"
)


def render_enonce(source: str) -> tuple[str, bool]:
    """Convertit les commandes textuelles courantes sans modifier les mathématiques."""
    source = re.sub(r"(\\begin\{itemize\})\[label=\$-\$\]", r"\1", source)
    tokens = list(_TOKEN.finditer(source))
    unsupported = False

    def parse(start: int, stop_at_brace: bool = False) -> tuple[str, int]:
        nonlocal unsupported
        parts = []
        i = start
        while i < len(tokens):
            token = tokens[i]
            value = token.group()
            if token.lastgroup == "brace":
                if value == "}" and stop_at_brace:
                    return "".join(parts), i + 1
                if value == "{":
                    if i + 1 < len(tokens) and tokens[i + 1].group() == r"\sl":
                        inner, i = parse(i + 2, True)
                        parts.append(f"<em>{inner}</em>")
                    else:
                        inner, i = parse(i + 1, True)
                        parts.append(inner)
                    continue
                unsupported = True
                parts.append(escape(value))
            elif token.lastgroup == "comment":
                pass
            elif token.lastgroup == "math":
                parts.append(escape(value))
            elif token.lastgroup == "text":
                parts.append(escape(value).replace("~", "&nbsp;"))
            else:
                command = value[1:]
                if command in {"defined", "textbf", "textsf", "guillemets", "mathspoint"} and i + 1 < len(tokens) and tokens[i + 1].group() == "{":
                    inner, i = parse(i + 2, True)
                    wrappers = {
                        "defined": ("<strong>", "</strong>"),
                        "textbf": ("<strong>", "</strong>"),
                        "textsf": ("<span style='font-family:sans-serif'>", "</span>"),
                        "guillemets": ("« ", " »"),
                        "mathspoint": ("", ""),
                    }
                    left, right = wrappers[command]
                    parts.append(left + inner + right)
                    continue
                if command in {"begin", "end"} and i + 3 < len(tokens) and tokens[i + 1].group() == "{" and tokens[i + 3].group() == "}":
                    environment = tokens[i + 2].group()
                    tags = {"itemize": ("<ul>", "</ul>"), "enumerate": ("<ol>", "</ol>"), "center": ("<div style='text-align:center'>", "</div>")}
                    if environment in tags:
                        parts.append(tags[environment][command == "end"])
                        i += 4
                        continue
                    if command == "begin":
                        end_marker = f"\\end{{{environment}}}"
                        end = source.find(end_marker, token.start())
                        if end >= 0:
                            end += len(end_marker)
                            parts.append(f"<pre>{escape(source[token.start():end])}</pre>")
                            unsupported = True
                            while i < len(tokens) and tokens[i].start() < end:
                                i += 1
                            continue
                if command == "item":
                    parts.append("<li>")
                elif command == "subitem":
                    parts.append("<br> ")
                elif command in {"par", "smallskip", "medskip"}:
                    parts.append("<br>")
                elif command in {"noindent", "centering", "hfill"}:
                    pass
                elif command == "sl":
                    parts.append("")
                elif command in {"vskip", "hskip"}:
                    if i + 1 < len(tokens) and tokens[i + 1].lastgroup == "text":
                        text = tokens[i + 1].group()
                        dimension = re.match(r"\s*\d+(?:\.\d+)?\s*(?:pt|cm|mm|em|ex)", text)
                        if dimension:
                            parts.append("<br>" if command == "vskip" else " ")
                            parts.append(escape(text[dimension.end():]))
                            i += 2
                            continue
                    unsupported = True
                    parts.append(escape(value))
                elif command in {"%", "$", "{", "}", "&", "_", "#"}:
                    parts.append(escape(command))
                else:
                    unsupported = True
                    parts.append(escape(value))
            i += 1
        if stop_at_brace:
            unsupported = True
        return "".join(parts), i

    html, _ = parse(0)
    return html, unsupported
