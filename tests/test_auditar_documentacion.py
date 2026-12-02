"""Pruebas del auditor; los documentos de prueba se crean fuera del checkout."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "auditar_documentacion.py"
SPEC = importlib.util.spec_from_file_location("auditor", SCRIPT)
auditor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(auditor)
BASE_DOCUMENT_COUNT = len(auditor.ROOT_DOCUMENTS) + len(auditor.FOLDERS) * 2 + 1

GATE = """# Gate de prueba

ID: GATE-001
Estado: en curso

## Criterios de aceptación

- [ ] Comprobar el entregable.

## Evidencias y referencias

Pendiente de revisar.

## Cierre

Pendiente.
"""


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ooe-tests-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.readme = self.root / "README.md"
        for name in auditor.ROOT_DOCUMENTS:
            (self.root / name).write_text("# Documento\n", encoding="utf-8")
        for folder in auditor.FOLDERS:
            directory = self.root / folder
            directory.mkdir()
            for name in ("README.md", "PLANTILLA.md"):
                (directory / name).write_text("# Documento\n", encoding="utf-8")
        self.gate = self.root / auditor.FOLDERS[0] / "GATE-001-prueba.md"
        self.gate.write_text(GATE, encoding="utf-8")

    def errors(self):
        return auditor.audit(self.root)[0]

    def assert_error(self, expected):
        self.assertTrue(any(expected in error for error in self.errors()), self.errors())

    def test_valid_project(self):
        self.assertEqual(auditor.audit(self.root), ([], BASE_DOCUMENT_COUNT, 0, 1))

    def test_required_document_missing(self):
        (self.root / "ONEDRIVE_INVENTARIO.md").unlink()
        self.assert_error("Falta documento requerido")

    def test_quality_system_documents_are_required(self):
        for name in ("CONTROL_DOCUMENTAL.md", "SISTEMA_CALIDAD.md"):
            with self.subTest(name=name):
                (self.root / name).unlink(missing_ok=True)
                self.assert_error(f"Falta documento requerido: {name}")

    def test_duplicate_control_id_reports_both_rows(self):
        register = self.root / "CONTROL_DOCUMENTAL.md"
        register.write_text(
            "# Control documental\n"
            "## Registro de controles\n"
            "| ID y fecha | Decisión |\n"
            "| --- | --- |\n"
            "| `CAL-004`, 1 de diciembre | En revisión |\n"
            "CAL-004, 2 de diciembre | Cerrado |\n",
            encoding="utf-8",
        )
        self.assertEqual(self.errors(), [
            "ID de control duplicado: CAL-004 en CONTROL_DOCUMENTAL.md, líneas 5 y 6",
        ])

    def test_control_references_and_examples_do_not_count_as_rows(self):
        register = self.root / "CONTROL_DOCUMENTAL.md"
        register.write_text(
            "# Control documental\n"
            "## Registro de controles\n"
            "| ID y fecha | Evidencia |\n"
            "| --- | --- |\n"
            "| `CAL-001`, 1 de diciembre | Ver `CAL-002` |\n"
            "| `CAL-002`, 1 de diciembre | Control cerrado |\n"
            "```markdown\n"
            "| `CAL-001`, ejemplo | En revisión |\n"
            "```\n"
            "## Otras referencias\n"
            "| `CAL-001` | Evidencia previamente revisada |\n",
            encoding="utf-8",
        )
        self.assertEqual(self.errors(), [])

    def test_empty_document(self):
        self.readme.write_text(" \n", encoding="utf-8")
        self.assert_error("Documento vacío")

    def test_invalid_utf8(self):
        self.readme.write_bytes(b"\xff\xfe")
        self.assert_error("No se puede leer README.md")

    def test_valid_relative_link(self):
        self.readme.write_text("[Informe](AUDITORIA.md)\n", encoding="utf-8")
        self.assertEqual(auditor.audit(self.root), ([], BASE_DOCUMENT_COUNT, 1, 1))

    def test_broken_local_link(self):
        self.readme.write_text("[Falta](ausente.md)\n", encoding="utf-8")
        self.assert_error("Enlace local inválido")

    def test_directory_is_not_a_document_link(self):
        self.readme.write_text(f"[Carpeta]({auditor.FOLDERS[0]})\n", encoding="utf-8")
        self.assert_error("Enlace local inválido")

    def test_link_outside_root(self):
        self.readme.write_text("[Fuera](../fuera.md)\n", encoding="utf-8")
        self.assert_error("Enlace local inválido")

    def test_encoded_path(self):
        (self.root / "mi informe.md").write_text("# Informe\n", encoding="utf-8")
        self.readme.write_text("[Informe](mi%20informe.md)\n", encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_link_with_parentheses(self):
        (self.root / "informe(final).md").write_text("# Informe\n", encoding="utf-8")
        self.readme.write_text("[Informe](informe(final).md)\n", encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_link_with_optional_title(self):
        self.readme.write_text('[Informe](AUDITORIA.md "Auditoría")\n', encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_angle_bracket_path(self):
        (self.root / "mi informe.md").write_text("# Informe\n", encoding="utf-8")
        self.readme.write_text("[Informe](<mi informe.md>)\n", encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_external_links_and_anchors_are_not_fetched(self):
        self.readme.write_text("[Web](https://example.invalid/x) [Sección](#sin-comprobar)\n", encoding="utf-8")
        self.assertEqual(auditor.audit(self.root), ([], BASE_DOCUMENT_COUNT, 0, 1))

    def test_malformed_url_has_diagnostic(self):
        self.readme.write_text("[URL inválida](https://[)\n", encoding="utf-8")
        self.assert_error("Enlace inválido")

    def test_fenced_code_is_not_a_link(self):
        self.readme.write_text("```md\n[Ejemplo](ausente.md)\n```\n", encoding="utf-8")
        self.assertEqual(auditor.audit(self.root), ([], BASE_DOCUMENT_COUNT, 0, 1))

    def test_longer_indented_closing_fence(self):
        self.readme.write_text("  ```md\n[Ejemplo](ausente.md)\n  ````\n", encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_inline_code_with_two_backticks(self):
        self.readme.write_text("Ejemplo: ``[Ejemplo](ausente.md)``.\n", encoding="utf-8")
        self.assertEqual(auditor.audit(self.root), ([], BASE_DOCUMENT_COUNT, 0, 1))

    def test_gate_metadata_inside_code_is_not_real(self):
        self.gate.write_text("```md\n" + GATE + "```\n", encoding="utf-8")
        self.assert_error("ID de gate válido")

    def test_duplicate_gate_id(self):
        self.gate.with_name("GATE-001-duplicado.md").write_text(GATE, encoding="utf-8")
        self.assert_error("ID duplicado")

    def test_repeated_id_field_is_ambiguous(self):
        self.gate.write_text(GATE + "\nID: GATE-002\n", encoding="utf-8")
        self.assert_error("ID de gate válido")

    def test_filename_and_id_must_match(self):
        self.gate.rename(self.gate.with_name("GATE-002-prueba.md"))
        self.assert_error("El nombre no coincide con el ID")

    def test_invalid_state(self):
        self.gate.write_text(GATE.replace("Estado: en curso", "Estado: aprobado"), encoding="utf-8")
        self.assert_error("Estado de gate inválido")

    def test_repeated_state_field_is_ambiguous(self):
        self.gate.write_text(GATE + "\nEstado: cerrado\n", encoding="utf-8")
        self.assert_error("Estado de gate inválido")

    def test_missing_required_section(self):
        self.gate.write_text(GATE.replace("## Cierre", "## Otro"), encoding="utf-8")
        self.assert_error("Falta sección")

    def test_closed_gate_cannot_have_pending_criteria(self):
        self.gate.write_text(GATE.replace("Estado: en curso", "Estado: cerrado"), encoding="utf-8")
        self.assert_error("Gate cerrado con criterios pendientes")

    def test_closed_gate_with_completed_criteria(self):
        content = GATE.replace("Estado: en curso", "Estado: cerrado").replace("- [ ]", "- [x]")
        self.gate.write_text(content, encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_example_checkbox_does_not_reopen_closed_gate(self):
        content = GATE.replace("Estado: en curso", "Estado: cerrado").replace("- [ ]", "- [x]")
        self.gate.write_text(content + "\n```md\n- [ ] Solo un ejemplo\n```\n", encoding="utf-8")
        self.assertEqual(self.errors(), [])

    def test_git_metadata_is_not_a_document(self):
        directory = self.root / ".git"
        directory.mkdir()
        (directory / "ignorar.md").write_bytes(b"\xff")
        self.assertEqual(auditor.audit(self.root), ([], BASE_DOCUMENT_COUNT, 0, 1))

    def test_symlink_to_external_document(self):
        with tempfile.TemporaryDirectory(prefix="ooe-external-") as external:
            outside = Path(external) / "original.md"
            outside.write_text("# Externo\n", encoding="utf-8")
            (self.root / "externo.md").symlink_to(outside)
            self.assert_error("Documento fuera del repositorio")

    def test_cli_exit_codes(self):
        for valid in (True, False):
            with self.subTest(valid=valid):
                self.readme.write_text("# Válido\n" if valid else "[Falta](ausente.md)\n", encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-B", str(SCRIPT), "--root", str(self.root)],
                    cwd=self.root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0 if valid else 1, result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_cli_rejects_missing_root(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root / "ausente")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("directorio existente", result.stderr)


if __name__ == "__main__":
    unittest.main()
