from __future__ import annotations

import re
import json
import subprocess
from pathlib import Path

from assistant.models.config import Config
from assistant.utils.resolve import resolve_executable
from assistant.utils.misc import insert_nested

LATEXMK_ARGS = (
    "-interaction=nonstopmode",
    "-file-line-error",
    "-lualatex",
    "-shell-escape",
    "-recorder",
)

def compile_latex(
    tex_file: str | Path,
    args: list[str] | tuple[str, ...] = LATEXMK_ARGS,
    motor: str = "latexmk",
    outputdir: str | Path | None = None,
    logger=print,
    config:Config|None=None
    ):
    """
    Compile a LaTeX file using the specified engine and arguments.
    """
    if outputdir is None:
        outputdir = tex_file.parent
        tex_file = Path(tex_file)
    else:
        outputdir = Path(outputdir)
        tex_file = outputdir / Path(tex_file)
    if not tex_file.exists():
        raise FileNotFoundError(f"The specified LaTeX file does not exist: {tex_file}")

    try:
        executable_path = resolve_executable(motor, config=config)
    except KeyError:
        raise ValueError(f"No executable configuration found for motor: {motor}")

    cmd = [str(executable_path), *args, f"-output-directory={outputdir}", str(tex_file)]
    logger(f"Running command: {' '.join(cmd)}")

    logger(f"motor = {motor}")
    logger(f"executable_path = {executable_path}")
    logger(f"cmd = {cmd}")

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    logger(f"Command    : {result.args}")
    logger(f"Return code: {result.returncode}")
    logger("STDOUT:")
    logger(result.stdout)
    logger("STDERR:")
    logger(result.stderr)

    return result

def check_code_index_data(code_labels_dir, texmf_dir, config:Config|None=None, logger=print):
    """
    Check if the code index data is up-to-date with the LaTeX
    source files.
    If not, recompile the LaTeX files to update the data.
    """
    failed = False
    for tex_file in code_labels_dir.glob("*.tex"):
        compile = False
        data_path = tex_file.with_name(tex_file.stem + "-data.txt")
        if not data_path.exists():
            logger(f"File {data_path} does not exist. Compiling {tex_file}.")
            compile = True
        elif data_path.stat().st_mtime < tex_file.stat().st_mtime:
            logger(f"File {data_path} is older than {tex_file}. Recompiling.")
            compile = True

        sty_file_name = None

        if config is not None:
            catalogues = config.catalogues
        else:
            logger("check_code_index_data:No config provided, catalogues will be empty.")
            catalogues = {}
        for key in catalogues.keys():
            catalogue = catalogues[key]
            if tex_file.name == catalogue.tex_file_name:
                sty_file_name = catalogue.sty_file_name

        if sty_file_name is not None:
            logger(f"Checking package {sty_file_name}")
            package_path = next(texmf_dir.rglob(sty_file_name), None)

            if package_path is None:
                logger(f"Fichier introuvable {sty_file_name} dans {texmf_dir}")
                failed = True
            else:
                logger(f"Analysing package {sty_file_name} at {package_path}")
                if data_path.exists() and data_path.stat().st_mtime < package_path.stat().st_mtime:
                    logger(f"File {data_path} is older than package {package_path}. Recompiling.")
                    compile = True
        
        if compile:
            result = compile_latex(
                tex_file, args=[*LATEXMK_ARGS, "-g"], logger=logger, config=config
            )
            if result.returncode != 0:
                logger(f"Compilation of {tex_file} failed. Please check the LaTeX file.")
                failed = True
            elif not data_path.exists():
                logger(f"Compilation did not produce {data_path}.")
                failed = True
    return int(failed)

def update_code_index(
        code_labels_dir:Path|str,
        code_index_dir:Path|str,
        texmf_dir:Path|str,
        config:Config|None=None,
        code_index_file_name:str|None=None,
        logger=print
        ) -> int:
    """
    Update the code index with the latest data from the LaTeX
    source files
    """
    if code_labels_dir is None or texmf_dir is None:
        logger("Warning: code_labels_dir or texmf_dir is None. Skipping check_code_index_data.")
        return 1
    result = check_code_index_data(
        code_labels_dir=code_labels_dir,
        texmf_dir=texmf_dir,
        config=config,
        logger=logger
        )
    if result:
        logger("Code index not updated because of the errors above.")
        return result

    code_index_data = {}
    for data_file in code_labels_dir.glob("*-data.txt"):
        with open(data_file, "r", encoding="utf-8") as f:
            for line in f:
                codes_values = line.strip().split('|:|')
                insert_nested(code_index_data, codes_values)
    
    if code_index_file_name is None:
        code_index_file_name = (
            config.settings.current.code_index_file_name if config is not None
            else "code_index.json"
        )

    code_index_file = code_index_dir / code_index_file_name
    with open(code_index_file, "w", encoding="utf-8") as f:
            json.dump(code_index_data, f, ensure_ascii=False, indent=4)
    logger(f"Updated code index at {code_index_file}")
    return result


def get_pattern(types_dict, doc_type, extension=None):
        doc_dict = types_dict.get(doc_type, {})
        if extension is None:
            return doc_dict.name_pattern
        return doc_type + doc_dict.name_pattern.replace('([A-Za-z_\\.]+)$', f'{extension}$')

_LATEX_TEXT_REPLACEMENTS = {
    "oe": "œ",
    "OE": "Œ",
    "ae": "æ",
    "AE": "Æ",
    "ss": "ß",
    "&": "&",
    "%": "%",
    "#": "#",
    "_": "_",
    "$": "$",
    "~": " "
}

_LATEX_TEXT_PATTERN = re.compile(
    r"\\(" + "|".join(map(re.escape, _LATEX_TEXT_REPLACEMENTS.keys())) + r")\s*"
)

def latex_text_to_unicode(text: str) -> str:
    """Convertit quelques macros LaTeX textuelles en Unicode."""

    # \oe, \AE, \%, ... en consommant l'espace éventuel après la commande
    text = _LATEX_TEXT_PATTERN.sub(
        lambda m: _LATEX_TEXT_REPLACEMENTS[m.group(1)],
        text,
    )

    # Accents : \'e, \`a, \^o, \"u...
    accents = {
        "'": {
            "a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú",
            "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú",
        },
        "`": {
            "a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù",
            "A": "À", "E": "È", "I": "Ì", "O": "Ò", "U": "Ù",
        },
        "^": {
            "a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û",
            "A": "Â", "E": "Ê", "I": "Î", "O": "Ô", "U": "Û",
        },
        '"': {
            "a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü",
            "A": "Ä", "E": "Ë", "I": "Ï", "O": "Ö", "U": "Ü",
        },
        "~": {
            "a": "ã", "n": "ñ", "o": "õ",
            "A": "Ã", "N": "Ñ", "O": "Õ",
        },
    }

    def repl(match):
        accent = match.group(1)
        letter = match.group(2)
        return accents.get(accent, {}).get(letter, match.group(0))

    text = re.sub(r'\\([\'`^"~])([A-Za-z])', repl, text)

    # ~ nu en LaTeX = espace insécable
    text = text.replace("~", "\u00a0")


    return text