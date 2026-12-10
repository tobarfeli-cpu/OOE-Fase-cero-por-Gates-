"""Functional regressions using the real template and in-memory W05 sheets.

The loader is the only input seam replaced. The Word, Markdown, HTML and TSV
writers run normally against temporary directories. No XLSX is created or
saved: a sentinel file proves that generation leaves its input unchanged.
"""

import copy
import csv
import importlib.util
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

from docx import Document
from docx.oxml.ns import qn
from PIL import Image


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "property_brief.py"
SPEC = importlib.util.spec_from_file_location("property_brief_under_test", SCRIPT)
brief = importlib.util.module_from_spec(SPEC)
with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
    SPEC.loader.exec_module(brief)


def word_text(path):
    """Read body text in document order, including tables and hyperlink labels."""
    return "\n".join(node.text or "" for node in Document(path).element.body.iter(qn("w:t")))


class Sheet:
    def __init__(self, rows):
        self.rows = rows

    @property
    def values(self):
        return iter(tuple(row) for row in self.rows)


class Book:
    def __init__(self, sheets):
        self.sheets = sheets
        self.closed = False

    def __getitem__(self, name):
        return Sheet(self.sheets[name])

    def __contains__(self, name):
        return name in self.sheets

    def close(self):
        self.closed = True


class PropertyBriefTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ooe-property-brief-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.w05 = self.root / "W05_TEST_ONLY.xlsx"
        self.original = b"TEST_ONLY W05 sentinel: generation must not alter these bytes.\n"
        self.w05.write_bytes(self.original)
        Image.new("RGB", (320, 180), "white").save(self.root / "evidence.png")
        self.output = self.root / "delivery" / "Property_Brief_TEST_ONLY.docx"
        self.output.parent.mkdir()
        self.sheets = self.valid_sheets()

    def valid_sheets(self):
        metadata = {
            "Case": "OOE-PR18-TEST_ONLY",
            "Revision": "REV00_TEST_ONLY",
            "Date": "2026-12-10",
            "Language": "EN",
            "Jurisdiction": "SYNTHETIC JURISDICTION TEST_ONLY",
            "G1": "OPEN - pending Felipe decision - TEST_ONLY",
            "Address": "Synthetic parcel; no real property",
            "Scope": "Functional demonstration only",
            "Summary": "Synthetic data for generator regression tests.",
        }
        instruction = "Show TEST_ONLY on the synthetic site plan."
        verification = "Confirm the TEST_ONLY label in EV-TEST-01."
        controls = "AR-04 P05"
        pending = [
            ["PB-01", "Open", 1, "Synthetic local evidence", "Check traceability", "EV-TEST-01", "Felipe TEST_ONLY", "Inspect synthetic evidence", "https://example.invalid/research", "REV00_TEST_ONLY"],
            ["PB-02", "Pending", 2, "Synthetic external record", "Demonstrate external route", "EV-TEST-02", "Felipe TEST_ONLY", "Obtain synthetic record", "https://example.invalid/external", "REV00_TEST_ONLY"],
        ]
        code = {
            "ID": "CODE-01", "System": "01 | Test design", "Title": "Synthetic design decision",
            "Type": "Design decision", "Jurisdiction": metadata["Jurisdiction"],
            "Code": "TEST_ONLY", "Edition": "TEST_ONLY", "Section": "DEMO-01",
            "Table": "N/A", "Amendment": "N/A", "Trigger": "Synthetic layout",
            "Applicability": "Confirmed", "Rationale": "Test fixture only",
            "Source": "https://example.invalid/design", "Consulted": "2026-12-10",
            "Instruction": instruction, "Verification": verification, "Controls": controls,
            "DR ID": "DR-TEST-01", "Evidence ID": "EV-TEST-01", "Pending ID": "",
        }
        figure = {
            "Slot": "ENVELOPE", "Title": "Synthetic envelope TEST_ONLY", "Image": "evidence.png",
            "Evidence": "EV-TEST-01", "Revision": "REV00_TEST_ONLY", "Units": "synthetic units",
            "Scale": "NTS", "Link": "https://example.invalid/evidence", "Condition": "TEST_ONLY",
            "Pending ID": "",
        }
        return {
            "PB Issue": [[key, value] for key, value in metadata.items()],
            "PB Pending": [list(brief.PENDING), *pending],
            "PB Actions": [list(brief.ACTION_COLUMNS), ["PB-01", "Research", "", "TEST_ONLY research data"], ["PB-02", "External", "Synthetic field evidence required", "TEST_ONLY external data"]],
            "PB Codes": [list(brief.CODES), [code[name] for name in brief.CODES]],
            "PB Figures": [list(brief.FIGURES), [figure[name] for name in brief.FIGURES]],
            "PB Narrative": [["Heading", "Finding"], ["1 | Property Snapshot", "Synthetic parcel: no real property or approval."]],
            "PB History": [["ID", "Revision", "Status"], ["PB-01", "REV00_TEST_ONLY", "Open"], ["PB-02", "REV00_TEST_ONLY", "Pending"]],
            "Design Requirements": [["DR ID", "Class", "Area", "Source", "Instruction", "Verification", "Controls", "Owner", "Acceptance evidence"], ["DR-TEST-01", "Design", "Synthetic plan", "CODE-01 / EV-TEST-01", instruction, verification, controls, "Felipe TEST_ONLY", "EV-TEST-01 / synthetic sheet"]],
            "AR Checklist": [["ID"], ["AR-04"]],
            "Permit Readiness": [["ID"], ["P05"]],
        }

    def paths(self):
        return [self.output, *(self.output.with_suffix(suffix) for suffix in (".chat.md", ".actions.html", ".handoff.tsv"))]

    def set_code(self, name, value):
        self.sheets["PB Codes"][1][self.sheets["PB Codes"][0].index(name)] = value

    def deliver(self, **options):
        book = Book(copy.deepcopy(self.sheets))
        with patch.object(brief, "load_workbook", return_value=book):
            brief.generate(self.w05, self.output, **options)
        return book

    def output_state(self):
        return {str(path.relative_to(self.output.parent)): path.read_bytes()
                for path in self.output.parent.rglob("*") if path.is_file()}

    def old_delivery(self):
        for index, path in enumerate(self.paths()):
            path.write_bytes(f"EXISTING VALID DELIVERY {index}: preserve exactly\n".encode())
        (self.output.parent / "unrelated_user_note.txt").write_text("Keep this user file.\n", encoding="utf-8")
        return self.output_state()

    def handoff_rows(self):
        with self.output.with_suffix(".handoff.tsv").open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    def assert_input_unchanged(self):
        self.assertEqual(self.w05.read_bytes(), self.original)

    def assert_rejected(self, message):
        before = self.output_state()
        with self.assertRaisesRegex(ValueError, message):
            self.deliver()
        self.assertEqual(self.output_state(), before)
        self.assert_input_unchanged()

    def test_valid_generation_produces_four_linked_outputs_and_keeps_input(self):
        template_before = brief.TEMPLATE.read_bytes()
        book = self.deliver()
        self.assertTrue(book.closed)
        self.assertEqual(set(self.output_state()), {p.name for p in self.paths()})
        text = word_text(self.output)
        chat = self.output.with_suffix(".chat.md").read_text(encoding="utf-8")
        panel = self.output.with_suffix(".actions.html").read_text(encoding="utf-8")
        for content in (text, chat, panel):
            for marker in ("OOE-PR18-TEST_ONLY", "REV00_TEST_ONLY", "OPEN - pending Felipe decision - TEST_ONLY", "PB-01"):
                self.assertIn(marker, content)
        for content in (text, panel):
            self.assertIn("PB-02", content)
        self.assertNotIn("PB-02", chat, "The chat must concentrate on one pending item")
        self.assertIn(self.output.name, chat)
        self.assertIn(self.output.with_suffix(".actions.html").name, chat)
        self.assertIn(self.output.name, panel)
        self.assertIn("Investigación de ChatGPT", chat)
        self.assertNotIn("Solicitud para ChatGPT", chat)
        handoff = self.handoff_rows()
        self.assertEqual(len(handoff), 1)
        row = handoff[0]
        for field, expected in {"DR ID": "DR-TEST-01", "Property Brief ID": "CODE-01", "Evidence": "EV-TEST-01", "Controls": "AR-04 P05"}.items():
            self.assertEqual(row[field], expected)
            self.assertIn(expected, text)
        self.assert_input_unchanged()
        self.assertEqual(brief.TEMPLATE.read_bytes(), template_before)

    def test_no_open_pending_items_does_not_release_g1(self):
        self.sheets["PB Pending"] = self.sheets["PB Pending"][:1]
        self.sheets["PB Actions"] = self.sheets["PB Actions"][:1]
        self.sheets["PB History"] = self.sheets["PB History"][:1]
        self.deliver()
        word = word_text(self.output)
        chat = self.output.with_suffix(".chat.md").read_text(encoding="utf-8")
        panel = self.output.with_suffix(".actions.html").read_text(encoding="utf-8")
        for content in (word, chat, panel):
            self.assertIn("OPEN - pending Felipe decision - TEST_ONLY", content)
            self.assertNotIn("Released", content)
        self.assertIn("registered", word.lower())
        self.assertIn("coverage", word.lower())
        self.assertIn("No hay pendientes abiertos registrados.", chat)
        self.assertIn("no certifica", chat)
        self.assertIn("completo", chat)
        self.assertIn("No hay pendientes abiertos registrados.", panel)
        self.assertEqual(len(self.handoff_rows()), 1)
        self.assert_input_unchanged()

    def complete_guidance(self, identifier="PB-02"):
        guide = {
            "ID": identifier, "Revision": "REV00_TEST_ONLY", "Checked on": "2026-12-10",
            "Sources checked": "Synthetic W05 and https://example.invalid/external",
            "Attempt": "Searched the TEST_ONLY record index using the known identifier.",
            "Result": "Synthetic records require an account to retrieve the requested PDF.",
            "Steps": "1. Open the synthetic record page.\n2. Search the known TEST_ONLY identifier.",
            "Return evidence": "Return the synthetic PDF or a screenshot of the search result.",
        }
        self.sheets["PB Guidance"] = [list(brief.GUIDE_COLUMNS), [guide[key] for key in brief.GUIDE_COLUMNS]]
        return guide

    def test_table_presentation_preserves_input_content_links_and_evidence_image(self):
        self.deliver()
        document = Document(self.output)
        text = word_text(self.output)
        self.assertTrue(document.tables, "Comparable source fields should have a table presentation")
        metadata = dict(self.sheets["PB Issue"])
        for key in ("Case", "Revision", "Date", "Jurisdiction", "G1", "Address", "Scope", "Summary"):
            with self.subTest(metadata=key):
                self.assertIn(str(metadata[key]), text)
        for sheet in ("PB Pending", "PB Actions", "PB Codes"):
            for row in self.sheets[sheet][1:]:
                for value in row:
                    if value is not None and str(value):
                        with self.subTest(sheet=sheet, value=value):
                            self.assertIn(str(value), text)
        links = {relationship.target_ref for relationship in document.part.rels.values()
                 if relationship.is_external}
        self.assertIn("https://example.invalid/design", links)
        self.assertIn("https://example.invalid/research", links)
        self.assertIn("https://example.invalid/external", links)
        self.assertIn("https://example.invalid/evidence", links)
        images = [relationship.target_part.blob for relationship in document.part.rels.values()
                  if relationship.reltype.endswith('/image')]
        self.assertIn((self.root / "evidence.png").read_bytes(), images)
        row = self.handoff_rows()[0]
        self.assertEqual(row, {
            "DR ID": "DR-TEST-01", "Property Brief ID": "CODE-01", "Evidence": "EV-TEST-01",
            "Design instruction": self.sheets["Design Requirements"][1][4],
            "Planned verification": self.sheets["Design Requirements"][1][5],
            "Controls": "AR-04 P05", "Acceptance evidence": "EV-TEST-01 / synthetic sheet",
            "Applicability": "Confirmed",
        })
        self.assert_input_unchanged()

    def test_multiple_narrative_rows_keep_their_original_order(self):
        first = "FIRST: Existing structure inventory TEST_ONLY."
        second = "SECOND: Distinct construction limitation TEST_ONLY."
        self.sheets["PB Narrative"].extend([
            ["1 | Property Snapshot", first], ["1 | Property Snapshot", second],
        ])
        self.deliver()
        text = word_text(self.output)
        self.assertLess(text.index(self.sheets["PB Narrative"][1][1]), text.index(first))
        self.assertLess(text.index(first), text.index(second))
        self.assert_input_unchanged()

    def test_chosen_active_item_changes_only_chat_focus_not_word_inventory(self):
        self.deliver(pending_id="PB-02")
        text = word_text(self.output)
        chat = self.output.with_suffix(".chat.md").read_text(encoding="utf-8")
        panel = self.output.with_suffix(".actions.html").read_text(encoding="utf-8")
        self.assertIn("PB-02", chat)
        self.assertNotIn("PB-01", chat)
        for marker in ("PB-01", "PB-02"):
            self.assertIn(marker, text)
            self.assertIn(marker, panel)
        self.assertLess(text.index("PB-01"), text.index("PB-02"))
        self.assertIn("OPEN - pending Felipe decision - TEST_ONLY", chat)
        self.assert_input_unchanged()

    def test_unknown_or_closed_focus_is_rejected_without_replacing_delivery(self):
        before = self.old_delivery()
        with self.assertRaisesRegex(ValueError, "not active"):
            self.deliver(pending_id="PB-99")
        self.sheets["PB Pending"][1][1] = "Closed"
        self.sheets["PB History"][1][2] = "Closed"
        with self.assertRaisesRegex(ValueError, "not active"):
            self.deliver(pending_id="PB-01")
        self.assertEqual(self.output_state(), before)
        self.assert_input_unchanged()

    def test_current_complete_guidance_enables_one_documented_external_request(self):
        guide = self.complete_guidance()
        self.deliver(pending_id="PB-02")
        chat = self.output.with_suffix(".chat.md").read_text(encoding="utf-8")
        text = word_text(self.output)
        self.assertIn("Información por obtener", chat)
        self.assertNotIn("PB-01", chat)
        self.assertIn("https://example.invalid/external", chat)
        self.assertIn("TEST_ONLY external data", chat)
        for name in ("Checked on", "Sources checked", "Attempt", "Result", "Return evidence"):
            self.assertIn(guide[name], chat)
            self.assertIn(guide[name], text)
        for step in guide["Steps"].splitlines():
            self.assertIn(step, chat)
            self.assertIn(step, text)
        self.assert_input_unchanged()

    def test_stale_or_empty_guidance_allows_draft_but_keeps_research_with_chatgpt(self):
        for revision, attempt in (("REV_OLDER_TEST_ONLY", "Previous query"), ("REV00_TEST_ONLY", "")):
            with self.subTest(revision=revision, attempt=attempt):
                self.complete_guidance()
                self.sheets["PB Guidance"][1][brief.GUIDE_COLUMNS.index("Revision")] = revision
                self.sheets["PB Guidance"][1][brief.GUIDE_COLUMNS.index("Attempt")] = attempt
                self.deliver(pending_id="PB-02")
                chat = self.output.with_suffix(".chat.md").read_text(encoding="utf-8")
                self.assertIn("Investigación de ChatGPT", chat)
                self.assertNotIn("Información por obtener", chat)
                self.assertNotIn("Datos para copiar", chat)
                self.assertIn(revision, word_text(self.output))
                self.assert_input_unchanged()

    def test_invalid_guidance_id_or_date_is_rejected_before_publication(self):
        for kind in ("unknown", "duplicate", "bad-date"):
            with self.subTest(kind=kind):
                self.complete_guidance()
                if kind == "unknown":
                    self.sheets["PB Guidance"][1][0] = "PB-99"
                elif kind == "duplicate":
                    self.sheets["PB Guidance"].append(list(self.sheets["PB Guidance"][1]))
                else:
                    self.sheets["PB Guidance"][1][brief.GUIDE_COLUMNS.index("Checked on")] = "2026-02-30"
                self.assert_rejected("PB Guidance")

    def test_after_recorded_verification_the_next_open_item_becomes_focus(self):
        self.sheets["PB Pending"][1][1] = "Verified"
        self.sheets["PB History"].append(["PB-01", "REV00_TEST_ONLY", "Verified"])
        self.deliver()
        chat = self.output.with_suffix(".chat.md").read_text(encoding="utf-8")
        self.assertIn("PB-02", chat)
        self.assertNotIn("PB-01", chat)
        self.assertIn("Pendientes registrados abiertos: 1", chat)
        self.assertIn("OPEN - pending Felipe decision - TEST_ONLY", chat)
        self.assert_input_unchanged()

    def test_duplicate_dr_reports_id_and_both_rows_before_output(self):
        duplicate = copy.deepcopy(self.sheets["Design Requirements"][1])
        duplicate[8] = "Different evidence that must not silently replace the first row"
        self.sheets["Design Requirements"].append(duplicate)
        with self.assertRaises(ValueError) as result:
            self.deliver()
        message = str(result.exception)
        self.assertIn("DR-TEST-01", message)
        self.assertRegex(message, r"(?i)(?:rows?|filas?).*\b2\b.*\b3\b")
        self.assertEqual(self.output_state(), {})
        self.assert_input_unchanged()

    def test_blank_acceptance_evidence_is_empty_in_draft_handoff(self):
        self.sheets["Design Requirements"][1][8] = None
        self.deliver()
        self.assertEqual(set(self.output_state()), {p.name for p in self.paths()})
        self.assertEqual(self.handoff_rows()[0]["Acceptance evidence"], "")
        self.assertIn("OPEN - pending Felipe decision - TEST_ONLY", self.output.with_suffix(".chat.md").read_text(encoding="utf-8"))
        self.assert_input_unchanged()

    def test_code_id_does_not_match_longer_id(self):
        self.sheets["Design Requirements"][1][3] = "CODE-010 / EV-TEST-01"
        self.assert_rejected("CODE-01")

    def test_exact_code_id_in_multiple_references_is_accepted(self):
        self.sheets["Design Requirements"][1][3] = "CODE-010; CODE-01 / EV-TEST-01; CODE-02"
        self.deliver()
        self.assertEqual(self.handoff_rows()[0]["Property Brief ID"], "CODE-01")
        self.assert_input_unchanged()

    def test_missing_dr_with_blank_instruction_is_rejected_before_word(self):
        self.set_code("Instruction", None)
        self.set_code("DR ID", "DR-NOT-FOUND-TEST_ONLY")
        self.assert_rejected("DR-NOT-FOUND-TEST_ONLY")

    def test_blank_code_instruction_conflicting_with_linked_dr_is_rejected(self):
        self.set_code("Instruction", None)
        self.assert_rejected("CODE-01")

    def test_matching_blank_instruction_fields_allow_a_draft(self):
        for field, column in (("Instruction", 4), ("Verification", 5), ("Controls", 6)):
            self.set_code(field, None)
            self.sheets["Design Requirements"][1][column] = None
        self.deliver()
        self.assertEqual(set(self.output_state()), {p.name for p in self.paths()})
        row = self.handoff_rows()[0]
        self.assertEqual(row["DR ID"], "DR-TEST-01")
        self.assertEqual(row["Property Brief ID"], "CODE-01")
        for field in ("Design instruction", "Planned verification", "Controls"):
            self.assertEqual(row[field], "")
        self.assertIn("OPEN - pending Felipe decision - TEST_ONLY",
                      self.output.with_suffix(".chat.md").read_text(encoding="utf-8"))
        self.assert_input_unchanged()

    def test_duplicate_pending_id_is_rejected(self):
        self.sheets["PB Pending"].append(copy.deepcopy(self.sheets["PB Pending"][1]))
        self.assert_rejected("Missing or duplicate record ID")

    def test_pending_without_matching_history_is_rejected(self):
        self.sheets["PB History"] = self.sheets["PB History"][:1]
        self.assert_rejected("absent history")

    def test_mismatched_jurisdiction_is_rejected(self):
        self.set_code("Jurisdiction", "OTHER SYNTHETIC JURISDICTION")
        self.assert_rejected("Invalid code record CODE-01")

    def test_different_dr_instruction_is_rejected(self):
        self.sheets["Design Requirements"][1][4] = "A different instruction"
        self.assert_rejected("Unlinked design instruction CODE-01")

    def test_figure_without_evidence_is_rejected(self):
        self.sheets["PB Figures"][1][self.sheets["PB Figures"][0].index("Evidence")] = None
        self.assert_rejected("Missing figure provenance")

    def test_html_generation_failure_leaves_no_partial_delivery(self):
        for existing in (False, True):
            with self.subTest(existing=existing):
                before = self.old_delivery() if existing else self.output_state()
                with patch.object(brief, "save_panel", side_effect=OSError("injected HTML generation failure")) as writer:
                    with self.assertRaises(Exception):
                        self.deliver()
                self.assertTrue(writer.called)
                self.assertEqual(self.output_state(), before)
                self.assert_input_unchanged()

    def test_staging_creation_failure_preserves_delivery(self):
        real_mkdtemp = tempfile.mkdtemp
        for existing in (False, True):
            with self.subTest(existing=existing):
                before = self.old_delivery() if existing else self.output_state()
                injected = []

                def fail_stage(suffix=None, prefix=None, dir=None):
                    if dir is not None and Path(dir).resolve() == self.output.parent:
                        injected.append(True)
                        raise OSError("injected staging creation failure")
                    return real_mkdtemp(suffix=suffix, prefix=prefix, dir=dir)

                with patch.object(tempfile, "mkdtemp", side_effect=fail_stage):
                    with self.assertRaises(Exception):
                        self.deliver()
                self.assertTrue(injected, "The local staging creation fault was not exercised")
                self.assertEqual(self.output_state(), before)
                self.assert_input_unchanged()

    def assert_publish_rollback(self, failure_number, existing):
        before = self.old_delivery() if existing else self.output_state()
        destinations = {p.resolve() for p in self.paths()}
        real_replace = os.replace
        publication_count = 0
        injected = False

        def fail_publication(source, destination):
            nonlocal publication_count, injected
            if Path(destination).resolve() in destinations and not injected:
                publication_count += 1
                if publication_count == failure_number:
                    injected = True
                    raise OSError(f"injected publication failure {failure_number}")
            return real_replace(source, destination)

        with patch.object(os, "replace", side_effect=fail_publication):
            with self.assertRaises(Exception):
                self.deliver()
        self.assertTrue(injected, "The final-output publication fault was not exercised")
        self.assertEqual(self.output_state(), before)
        self.assert_input_unchanged()

    def test_second_file_publication_failure_removes_new_partial_files(self):
        self.assert_publish_rollback(2, existing=False)

    def test_third_file_publication_failure_removes_new_partial_files(self):
        self.assert_publish_rollback(3, existing=False)

    def test_second_file_publication_failure_restores_existing_files(self):
        self.assert_publish_rollback(2, existing=True)

    def test_third_file_publication_failure_restores_existing_files(self):
        self.assert_publish_rollback(3, existing=True)

    def test_publication_and_recovery_failure_retains_recoverable_backups(self):
        before = self.old_delivery()
        destinations = {p.resolve() for p in self.paths()}
        real_replace = os.replace
        publications = 0
        publication_failed = False
        recovery_failed = False

        def fail_publication_then_recovery(source, destination):
            nonlocal publications, publication_failed, recovery_failed
            if Path(destination).resolve() in destinations:
                if not publication_failed:
                    publications += 1
                    if publications == 2:
                        publication_failed = True
                        raise OSError("injected second-file publication failure")
                elif not recovery_failed:
                    recovery_failed = True
                    raise OSError("injected recovery failure")
            return real_replace(source, destination)

        with patch.object(os, "replace", side_effect=fail_publication_then_recovery):
            with self.assertRaises(RuntimeError) as result:
                self.deliver()
        self.assertTrue(publication_failed)
        self.assertTrue(recovery_failed)
        retained = [path for path in self.output.parent.iterdir() if path.is_dir()]
        self.assertEqual(len(retained), 1, "Recovery evidence must remain discoverable")
        self.assertIn(str(retained[0]), str(result.exception))
        for target in self.paths():
            recoverable = [path for path in retained[0].rglob(target.name)
                           if path.is_file() and path.read_bytes() == before[target.name]]
            self.assertTrue(recoverable, f"Original bytes are not recoverable for {target.name}")
        self.assertEqual((self.output.parent / "unrelated_user_note.txt").read_bytes(),
                         before["unrelated_user_note.txt"])
        self.assert_input_unchanged()

    @unittest.skipUnless(os.name == "posix", "Permission bits require a POSIX filesystem")
    def test_successful_publication_preserves_existing_private_file_modes(self):
        before = self.old_delivery()
        for target in self.paths():
            target.chmod(0o600)
        self.deliver()
        self.assertEqual(set(self.output_state()), set(before))
        for target in self.paths():
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600, target.name)
            self.assertNotEqual(target.read_bytes(), before[target.name])
        self.assertEqual((self.output.parent / "unrelated_user_note.txt").read_bytes(),
                         before["unrelated_user_note.txt"])
        self.assert_input_unchanged()


if __name__ == "__main__":
    unittest.main()
