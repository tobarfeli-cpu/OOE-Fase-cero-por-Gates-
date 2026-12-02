#!/usr/bin/env python3
"""Comprueba estructura, enlaces locales e identificadores de gates y controles.

No verifica el contenido ni los permisos de OneDrive, ni acredita evidencias.
Solo necesita la biblioteca estándar de Python 3.9 o posterior.
"""

import argparse
from pathlib import Path
import re
import string
import sys
from urllib.parse import unquote, urlsplit


FOLDERS = (
    "01_Project_Execution",
    "02_Authorization_Evidence",
    "03_Reviewer_Custody",
    "04_Independent_Register",
    "05_Recovery_Quarantine",
)
ROOT_DOCUMENTS = (
    "README.md",
    "AUDITORIA.md",
    "CONTROL_DOCUMENTAL.md",
    "ONEDRIVE_INVENTARIO.md",
    "SISTEMA_CALIDAD.md",
)
STATES = {"pendiente", "en curso", "en revisión", "cerrado"}


def without_fenced_code(content):
    """Omite bloques cercados conservando los saltos de línea."""
    lines = []
    fence = None
    for line in content.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line.rstrip("\r\n"))
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= fence[1] and not marker[2].strip():
                fence = None
            lines.append("\n")
        elif marker and (marker[1][0] != "`" or "`" not in marker[2]):
            fence = (marker[1][0], len(marker[1]))
            lines.append("\n")
        else:
            lines.append(line)
    return "".join(lines)


def without_inline_code(content):
    """Omite código en línea conservando los saltos de línea."""
    return re.sub(
        r"(?<!`)(`+)(?!`)(.*?)\1(?!`)",
        lambda match: " " + "\n" * match[0].count("\n"),
        content, flags=re.DOTALL,
    )


def inline_links(prose):
    """Extrae destinos de enlaces en línea con paréntesis equilibrados y título opcional."""
    for opening in re.finditer(r"(?<!\\)\[[^\]\n]*\]\(", prose):
        cursor = opening.end()
        while cursor < len(prose) and prose[cursor] in " \t":
            cursor += 1
        if cursor < len(prose) and prose[cursor] == "<":
            end = prose.find(">", cursor + 1)
            if end < 0 or "\n" in prose[cursor:end]:
                continue
            target = prose[cursor + 1:end]
            cursor = end + 1
        else:
            parts = []
            depth = 0
            while cursor < len(prose):
                char = prose[cursor]
                if char.isspace() or (char == ")" and depth == 0):
                    break
                if char == "\\" and cursor + 1 < len(prose) and prose[cursor + 1] in string.punctuation:
                    cursor += 1
                    parts.append(prose[cursor])
                else:
                    if char == "(":
                        depth += 1
                    elif char == ")":
                        depth -= 1
                    parts.append(char)
                cursor += 1
            if depth:
                continue
            target = "".join(parts)
        suffix = prose[cursor:]
        if re.match(r"[ \t]*\)", suffix) or re.match(
            r"[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^\)\n]*\))[ \t]*\)", suffix
        ):
            yield target


def audit_control_register(document, label):
    """Comprueba la unicidad del ID inicial de cada fila del registro."""
    first_rows = {}
    errors = []
    in_register = False
    for number, line in enumerate(document.splitlines(), start=1):
        if re.match(r"^ {0,3}#{1,2}(?:[ \t]|$)", line):
            in_register = line.strip() == "## Registro de controles"
        if not in_register or line.startswith(("    ", "\t")):
            continue
        first_cell, separator, _ = line.lstrip().removeprefix("|").partition("|")
        if not separator:
            continue
        row = re.match(
            r"(?P<ticks>`*)(?P<id>CAL-[0-9]{3,})(?P=ticks)(?=[, \t]|$)",
            first_cell.strip(),
        )
        if not row:
            continue
        control_id = row["id"]
        first = first_rows.setdefault(control_id, number)
        if first != number:
            errors.append(f"ID de control duplicado: {control_id} en {label}, líneas {first} y {number}")
    return errors


def audit(root):
    errors = []
    required = [root / name for name in ROOT_DOCUMENTS]
    for folder in FOLDERS:
        required.extend(root / folder / name for name in ("README.md", "PLANTILLA.md"))
    for path in required:
        if not path.is_file():
            errors.append(f"Falta documento requerido: {path.relative_to(root)}")

    gates = {}
    links = 0
    docs = sorted(p for p in root.rglob("*.md") if ".git" not in p.relative_to(root).parts)
    for path in docs:
        label = path.relative_to(root)
        if not path.resolve().is_relative_to(root):
            errors.append(f"Documento fuera del repositorio: {label}")
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeError, OSError) as exc:
            errors.append(f"No se puede leer {label}: {type(exc).__name__}")
            continue
        if not content.strip():
            errors.append(f"Documento vacío: {label}")
        document = without_fenced_code(content)
        if label == Path("CONTROL_DOCUMENTAL.md"):
            errors.extend(audit_control_register(document, label))
        prose = without_inline_code(document)
        for target in inline_links(prose):
            try:
                parsed = urlsplit(target)
            except ValueError:
                errors.append(f"Enlace inválido en {label}: {target}")
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = (path.parent / unquote(parsed.path)).resolve()
            if not destination.is_relative_to(root) or not destination.is_file():
                errors.append(f"Enlace local inválido en {label}: {target}")
            links += 1
        if path.parent == root / FOLDERS[0] and path.name.startswith("GATE-"):
            ids = re.findall(r"^ID: (.*)$", prose, re.MULTILINE)
            if len(ids) != 1 or not re.fullmatch(r"GATE-\d{3,}", ids[0]):
                errors.append(f"Falta ID de gate válido o hay varios campos ID: {label}")
                continue
            gate_id = ids[0]
            if gate_id in gates:
                errors.append(f"ID duplicado: {gate_id} en {label} y {gates[gate_id]}")
            gates[gate_id] = label
            if not re.fullmatch(re.escape(gate_id) + r"(?:-[\w-]+)?\.md", path.name):
                errors.append(f"El nombre no coincide con el ID: {label}")
            states = re.findall(r"^Estado: (.*)$", prose, re.MULTILINE)
            if len(states) != 1 or states[0] not in STATES:
                errors.append(f"Estado de gate inválido: {label}")
            for section in ("## Criterios de aceptación", "## Evidencias y referencias", "## Cierre"):
                if section not in prose.splitlines():
                    errors.append(f"Falta sección '{section}' en {label}")
            if states == ["cerrado"] and re.search(r"^- \[ \]", prose, re.MULTILINE):
                errors.append(f"Gate cerrado con criterios pendientes: {label}")
    return errors, len(docs), links, len(gates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("--root debe ser un directorio existente")
    errors, documents, links, gates = audit(root)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    print(f"Documentos: {documents}; enlaces locales: {links}; gates: {gates}; errores: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
