#!/usr/bin/env python3
"""Ensaya la recuperación local del libro ficticio identificado en GATE-001."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile


TAMANO_REFERENCIA = 307_674
SHA256_REFERENCIA = "23b093605e095ef40dc8b43533c4d431b4152c32d710077a7cfdf57e8cb2edf9"


def ensayar(libro: Path) -> int:
    """Restaura el libro de ensayo en un directorio temporal y devuelve su tamaño."""
    if not libro.is_file():
        raise ValueError("indica un archivo Excel local")
    with libro.open("rb") as entrada:
        original = entrada.read(TAMANO_REFERENCIA + 1)
    if len(original) != TAMANO_REFERENCIA or sha256(original).hexdigest() != SHA256_REFERENCIA:
        raise ValueError("el archivo no coincide con la copia ficticia aprobada para el ensayo")

    with TemporaryDirectory(prefix="ooe-wp01-") as temporal:
        raiz = Path(temporal)
        respaldo = raiz / "respaldo.zip"
        recuperado = raiz / "recuperado.xlsx"
        with ZipFile(respaldo, "x", compression=ZIP_DEFLATED) as archivo:
            archivo.writestr(recuperado.name, original)
        with ZipFile(respaldo) as archivo:
            recuperado.write_bytes(archivo.read(recuperado.name))

        if recuperado.read_bytes() != original:
            raise ValueError("el libro restaurado difiere de la referencia")
        with ZipFile(recuperado) as libro_restaurado:
            if libro_restaurado.testzip() is not None:
                raise ValueError("el Excel restaurado tiene errores de integridad")

    return len(original)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("libro", type=Path, help="ruta al Excel ficticio de GATE-001")
    args = parser.parse_args(argv)
    try:
        tamano = ensayar(args.libro)
    except (BadZipFile, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"PASS: recuperación local de {tamano} bytes, SHA-256 {SHA256_REFERENCIA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
