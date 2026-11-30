#!/usr/bin/env python3
"""Comprueba estructura documental, destinos locales e identidad de gates.

No verifica el contenido ni los permisos de OneDrive, ni acredita evidencias.
Solo necesita la biblioteca estándar de Python 3.9 o posterior.
"""

import argparse
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


FOLDERS = (
    "01_Project_Execution",
    "02_Authorization_Evidence",
    "03_Reviewer_Custody",
    "04_Independent_Register",
    "05_Recovery_Quarantine",
)
STATES = {"pendiente", "en curso", "en revisión", "cerrado"}


def audit(root):
    errors = []
    required = [root / "README.md", root / "AUDITORIA.md"]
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
        # Los ejemplos de código no son enlaces ni metadatos de un registro.
        prose = re.sub(r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1\s*$", "", content)
        prose = re.sub(r"`[^`\n]*`", "", prose)
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", prose):
            target = target.strip().removeprefix("<").removesuffix(">")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = (path.parent / unquote(parsed.path)).resolve()
            if not destination.is_relative_to(root) or not destination.is_file():
                errors.append(f"Enlace local inválido en {label}: {target}")
            links += 1
        if path.parent == root / FOLDERS[0] and path.name.startswith("GATE-"):
            match = re.search(r"^ID: (GATE-\d{3,})$", content, re.MULTILINE)
            if not match:
                errors.append(f"Falta ID de gate válido: {label}")
                continue
            gate_id = match.group(1)
            if gate_id in gates:
                errors.append(f"ID duplicado: {gate_id} en {label} y {gates[gate_id]}")
            gates[gate_id] = label
            if not re.fullmatch(re.escape(gate_id) + r"(?:-[\w-]+)?\.md", path.name):
                errors.append(f"El nombre no coincide con el ID: {label}")
            state = re.search(r"^Estado: (.+)$", content, re.MULTILINE)
            if not state or state.group(1) not in STATES:
                errors.append(f"Estado de gate inválido: {label}")
            for section in ("## Criterios de aceptación", "## Evidencias y referencias", "## Cierre"):
                if section not in content.splitlines():
                    errors.append(f"Falta sección '{section}' en {label}")
            if state and state.group(1) == "cerrado" and re.search(r"^- \[ \]", content, re.MULTILINE):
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
