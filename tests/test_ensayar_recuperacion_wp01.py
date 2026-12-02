from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import BadZipFile, ZipFile

from scripts import ensayar_recuperacion_wp01 as ensayo


class EnsayoWP01Tests(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.libro = Path(carpeta.name) / "TEST_ONLY.xlsx"
        with ZipFile(self.libro, "x") as archivo:
            archivo.writestr("xl/workbook.xml", "<workbook/>")
        self.original = self.libro.read_bytes()

    def referencia(self, contenido):
        return patch.multiple(
            ensayo,
            TAMANO_REFERENCIA=len(contenido),
            SHA256_REFERENCIA=sha256(contenido).hexdigest(),
        )

    def test_recupera_la_referencia_sin_modificar_el_original(self):
        with self.referencia(self.original):
            self.assertEqual(ensayo.ensayar(self.libro), len(self.original))
        self.assertEqual(self.libro.read_bytes(), self.original)
        self.assertEqual(list(self.libro.parent.iterdir()), [self.libro])

    def test_rechaza_otra_huella_con_el_mismo_tamano(self):
        otro = b"X" + self.original[1:]
        with self.referencia(otro), self.assertRaisesRegex(ValueError, "no coincide"):
            ensayo.ensayar(self.libro)

    def test_rechaza_un_respaldo_que_no_es_excel_legible(self):
        ilegible = b"Contenido de prueba sin archivo ZIP"
        self.libro.write_bytes(ilegible)
        with self.referencia(ilegible), self.assertRaises(BadZipFile):
            ensayo.ensayar(self.libro)
