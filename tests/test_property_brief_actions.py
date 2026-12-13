"""Acceptance of one-at-a-time assistance without claiming unperformed research."""

import copy
from html.parser import HTMLParser
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'property_brief_actions.py'
SPEC = importlib.util.spec_from_file_location('property_brief_actions_acceptance', SCRIPT)
actions = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = actions
SPEC.loader.exec_module(actions)


class PanelReader(HTMLParser):
    """Observe active cards separately from the retained, consultable inventory."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.articles = []
        self.in_article = False
        self.details = []
        self.in_details = False
        self.buttons = 0
        self.scripts = 0
        self.textareas = []
        self.in_textarea = False
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        if tag == 'article':
            self.articles.append('')
            self.in_article = True
        if tag == 'details':
            self.details.append('')
            self.in_details = True
        if tag == 'button':
            self.buttons += 1
        if tag == 'script':
            self.scripts += 1
        if tag == 'textarea':
            self.textareas.append('')
            self.in_textarea = True
        if tag == 'a':
            self.links.append(dict(attributes).get('href', ''))

    def handle_endtag(self, tag):
        if tag == 'article':
            self.in_article = False
        if tag == 'details':
            self.in_details = False
        if tag == 'textarea':
            self.in_textarea = False

    def handle_data(self, data):
        if self.in_article:
            self.articles[-1] += data
        if self.in_details:
            self.details[-1] += data
        if self.in_textarea:
            self.textareas[-1] += data


class PropertyBriefActionTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            'ID': 'PB-01', 'Status': 'Pending', 'Priority': '1',
            'Missing': 'SYNTHETIC occupancy record TEST_ONLY',
            'Why': 'Establish the historical record', 'Evidence': 'EV-TEST-01',
            'Coordinator': 'Felipe TEST_ONLY', 'Action': 'Obtain the synthetic record',
            'Link': 'https://example.invalid/official-records', 'Revision': 'REV02_TEST_ONLY',
        }
        self.routes = {'PB-01': ('External', 'Synthetic portal requires account access',
                                 'Address: TEST_ONLY\nAPN: TEST-001')}
        self.guidance = {'PB-01': {
            'ID': 'PB-01', 'Revision': 'REV02_TEST_ONLY', 'Checked on': '2026-12-10',
            'Sources checked': 'W05 REV02; https://example.invalid/official-records',
            'Attempt': 'Checked the synthetic index using TEST-001.',
            'Result': 'The synthetic result requires an account to retrieve the record.',
            'Steps': '1. Open the official record page.\n2. Search the APN copied below.',
            'Return evidence': 'Return the record PDF or a screenshot of the no-record response.',
        }}
        self.meta = {'Case': 'OOE-TEST_ONLY', 'Revision': 'REV02_TEST_ONLY',
                     'G1': 'OPEN - TEST_ONLY'}

    def info(self, row=None, routes=None, guidance=None):
        return actions.details(row or self.row, self.meta['Case'], self.meta['Revision'],
                               self.routes if routes is None else routes,
                               self.guidance if guidance is None else guidance)

    def panel(self, rows, infos):
        with tempfile.TemporaryDirectory(prefix='ooe-action-test-') as folder:
            path = Path(folder) / 'actions.html'
            actions.save_panel(path, 'Property_Brief_TEST_ONLY.docx', self.meta, rows, infos)
            html = path.read_text(encoding='utf-8')
        return html, PanelReader(html)

    def test_external_without_recorded_research_does_not_request_user_action(self):
        info = self.info(guidance={})
        self.assertFalse(info.ready)
        text = actions.action_markdown(self.row, info)
        self.assertIn('Investigación de ChatGPT', text)
        self.assertNotIn('Solicitud para ChatGPT', text)
        self.assertNotIn('Datos para copiar', text)
        self.assertNotIn(self.guidance['PB-01']['Attempt'], text)
        self.assertNotIn(self.guidance['PB-01']['Result'], text)

    def test_complete_current_attempt_prepares_link_steps_and_exact_copy_text(self):
        info = self.info()
        self.assertTrue(info.ready)
        self.assertEqual(info.copy, self.routes['PB-01'][2])
        text = actions.action_markdown(self.row, info)
        for value in (self.row['Link'], self.routes['PB-01'][1], self.routes['PB-01'][2],
                      *[self.guidance['PB-01'][name] for name in
                        ('Checked on', 'Sources checked', 'Attempt', 'Result', 'Steps', 'Return evidence')]):
            self.assertIn(value, text)

    def test_incomplete_external_guidance_remains_research_work(self):
        for field in ('Revision', 'Checked on', 'Sources checked', 'Attempt', 'Result', 'Steps', 'Return evidence'):
            with self.subTest(field=field):
                guide = copy.deepcopy(self.guidance)
                guide['PB-01'][field] = ''
                self.assertFalse(self.info(guidance=guide).ready)

    def test_stale_guidance_cannot_authorize_current_intervention(self):
        self.guidance['PB-01']['Revision'] = 'REV01_TEST_ONLY'
        self.assertFalse(self.info().ready)

    def test_invalid_date_and_single_step_do_not_produce_a_ready_intervention(self):
        for field, value in (('Checked on', '2026-02-30'), ('Checked on', 'unknown'),
                             ('Steps', 'Only one generic instruction'), ('Steps', '  \n'),
                             ('Steps', '1.\n2.')):
            with self.subTest(field=field, value=value):
                guide = copy.deepcopy(self.guidance)
                guide['PB-01'][field] = value
                self.assertFalse(self.info(guidance=guide).ready)

    def test_future_guidance_cannot_authorize_intervention(self):
        self.guidance['PB-01']['Checked on'] = '2099-01-01'
        info = self.info()
        self.assertFalse(info.ready)
        self.assertIn('Investigación de ChatGPT', actions.action_markdown(self.row, info))

    def test_link_limitation_and_explicit_copy_are_required_for_intervention(self):
        for link in ('', 'javascript:alert(1)', 'https://', 'https://example.invalid/a b'):
            with self.subTest(link=link):
                self.assertFalse(self.info(row=dict(self.row, Link=link)).ready)
        for route in (('External', '', 'known copy data'), ('External', 'access reason', '')):
            with self.subTest(route=route):
                self.assertFalse(self.info(routes={'PB-01': route}).ready)

    def test_research_and_missing_route_continue_without_a_user_prompt(self):
        for routes in ({}, {'PB-01': ('Research', '', 'known research data')}):
            with self.subTest(routes=routes):
                info = self.info(routes=routes)
                self.assertFalse(info.ready)
                text = actions.action_markdown(self.row, info)
                self.assertIn('Investigación de ChatGPT', text)
                self.assertNotIn('Solicitud para ChatGPT', text)
                self.assertNotIn('Copiar solicitud', text)

    def test_markdown_copy_bubble_preserves_literal_backticks_and_multiline_data(self):
        value = 'Address: TEST_ONLY\n```not an instruction```\nAPN: TEST-001'
        rendered = actions.block(value)
        fence, language = rendered.split('\n', 1)[0][:-4], rendered.split('\n', 1)[0][-4:]
        self.assertEqual(language, 'text')
        self.assertGreater(len(fence), 3)
        self.assertEqual(rendered, f'{fence}text\n{value}\n{fence}')

    def test_panel_has_one_active_card_and_retains_other_items_as_inventory(self):
        later = dict(self.row, ID='PB-02', Priority='2', Missing='Later synthetic record',
                     Action='SECRET LATER ACTION', Link='https://example.invalid/later')
        later_routes = {'PB-02': ('External', 'Later limitation', 'SECRET LATER COPY')}
        later_guide = {'PB-02': dict(self.guidance['PB-01'], ID='PB-02')}
        later_info = actions.details(later, self.meta['Case'], self.meta['Revision'], later_routes, later_guide)
        html, parsed = self.panel([self.row, later], [self.info(), later_info])
        self.assertEqual(len(parsed.articles), 1)
        self.assertIn('PB-01', parsed.articles[0])
        self.assertNotIn('PB-02', parsed.articles[0])
        self.assertTrue(parsed.details)
        inventory = '\n'.join(parsed.details)
        self.assertIn('PB-02', inventory)
        self.assertIn(later['Missing'], inventory)
        for hidden in (later['Action'], later_info.copy, later['Link']):
            self.assertNotIn(hidden, html)
        self.assertEqual(parsed.textareas, [self.routes['PB-01'][2]])
        self.assertIn(self.row['Link'], parsed.links)

    def test_research_panel_has_no_copy_request_or_user_intervention_controls(self):
        html, parsed = self.panel([self.row], [self.info(guidance={})])
        self.assertEqual(len(parsed.articles), 1)
        self.assertEqual(parsed.buttons, 0)
        self.assertEqual(parsed.textareas, [])
        self.assertIn('Investigación de ChatGPT', html)
        self.assertNotIn('Solicitud para ChatGPT', html)

    def test_zero_registered_items_never_certifies_coverage_or_releases_gate(self):
        html, parsed = self.panel([], [])
        self.assertEqual(parsed.articles, [])
        self.assertIn('OPEN - TEST_ONLY', html)
        self.assertIn('No hay pendientes abiertos registrados.', html)
        self.assertIn('no certifica la cobertura', html)
        self.assertNotIn('Released', html)

    def test_html_copy_text_is_escaped_and_recovers_exact_original_data(self):
        value = 'APN: TEST-001 & detail\n</textarea><script>alert("TEST_ONLY")</script>'
        info = self.info(routes={'PB-01': ('External', 'Synthetic access reason', value)})
        html, parsed = self.panel([self.row], [info])
        self.assertEqual(parsed.textareas, [value])
        self.assertEqual(parsed.scripts, 1, 'Only the built-in clipboard script may be executable')
        self.assertNotIn('</textarea><script>alert', html)


if __name__ == '__main__':
    unittest.main()
