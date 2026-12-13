"""Render a static, offline QA dashboard from a synthetic BOE reconciliation."""
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit


TEMPLATE = (Path(__file__).resolve().parents[1] / '01_Project_Execution/clearance_agent/templates'
            / 'reconciliation_dashboard.html')
APPLICABILITY = {
    None: 'Sin evaluación',
    'POTENTIAL_REVIEW': 'Candidato preliminar',
    'EXCLUDED_IN_SIMULATION': 'Excluido en simulación',
    'INSUFFICIENT_INFORMATION': 'Información insuficiente',
    'VERIFICATION_REQUIRED': 'Verificación requerida',
    'OUTSIDE_JURISDICTION': 'Fuera de jurisdicción',
    'HUMAN_REVIEW_REQUIRED': 'Revisión humana requerida',
}
COMPARISON = {
    'EXPECTED_CONFIRMED_IN_FIXTURE': 'Previsto y requerido en el ensayo',
    'NOT_REQUIRED_IN_FIXTURE': 'No requerido en el ensayo',
    'NEW_IN_FIXTURE': 'Nuevo en el ensayo',
    'MODIFIED_IN_FIXTURE': 'Modificado en el ensayo',
    'CLARIFICATION_REQUIRED': 'Requiere aclaración',
    'CONFLICT_REQUIRES_QA': 'Conflicto para QA',
}


def _trace(label, report):
    if report is None:
        return f'<h3>{label}</h3><p>Sin evaluación en esta revisión.</p>'
    source = report['source']
    url = source['url']
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname:
        raise ValueError('Catalog evidence requires an HTTPS source URL')
    facts = []
    for entry in report['evidence_trace']:
        location = entry['location']
        cell = f"{location['sheet']}, fila {location['row']}" if location else 'No localizado en W05'
        issue = f" · {entry['date_issue']}" if entry.get('date_issue') else ''
        text = f"{entry['evidence_id']} · {cell} · {entry['projected_state']}{issue}"
        facts.append(f'<li>{escape(text)}</li>')
    return (f"<h3>{label} · regla {escape(report['rule_version'])}</h3>"
            f"<p>{escape(report['justification'])}</p><ul>{''.join(facts)}</ul>"
            f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">'
            f"Fuente BOE · {escape(source['id'])}</a>")


def _row(item, before, after):
    identifier = item['procedure_id']
    comparison = item['comparison']
    changed = 'yes' if item['applicability_changed'] else 'no'
    fixture = item['fixture_item']
    note = (f"<p>{escape(fixture['evidence_ref'])} · {escape(fixture['reason'])}</p>"
            if fixture else '<p>Sin respuesta en el ensayo.</p>')
    qa = 'Pendiente' if item['qa_review_required'] else 'Sin revisión pendiente'
    return (
        f'<tr data-item="{escape(identifier)}" data-comparison="{escape(comparison)}" data-changed="{changed}">'
        f'<th scope="row">{escape(identifier)}</th>'
        f"<td>{APPLICABILITY[item['previous_applicability']]}</td>"
        f"<td>{APPLICABILITY[item['current_applicability']]}</td>"
        f'<td>{COMPARISON[comparison]}</td><td>{qa}</td>'
        f'<td class="width-detail"><details><summary>Ver evidencia</summary>'
        f"{_trace('Antes', before.get(identifier))}{_trace('Después', after.get(identifier))}"
        f'<h3>Respuesta ficticia</h3>{note}</details></td></tr>'
    )


def render_dashboard(report):
    fixture = report['fixture']
    if (report['mode'] != 'TEST_ONLY' or report['publication'] != 'BLOCKED'
            or fixture['kind'] != 'SYNTHETIC_AUTHORITY_RESPONSE' or report['municipal_disposition'] is not None
            or any(item['municipal_disposition'] is not None for item in report['differences'])):
        raise ValueError('Dashboard accepts only blocked synthetic reconciliations')
    before, after = report['history']
    items = report['differences']
    comparisons = dict.fromkeys(item['comparison'] for item in items)
    return Template(TEMPLATE.read_text(encoding='utf-8')).substitute(
        project=escape(after['project']), jurisdiction=escape(after['jurisdiction']),
        response_id=escape(fixture['response_id']), agency=escape(fixture['agency']),
        received_on=escape(fixture['received_on']), total=len(items),
        changed=sum(item['applicability_changed'] for item in items),
        pending=sum(item['qa_review_required'] for item in items),
        options=''.join(f'<option value="{escape(key)}">{COMPARISON[key]}</option>' for key in comparisons),
        rows=''.join(_row(item, before['results'], after['results']) for item in items),
        hashes=''.join(f'<li>{label}: <code>{escape(snapshot["w05_sha256"])}</code></li>'
                       for label, snapshot in (('Antes', before), ('Después', after))),
    )
