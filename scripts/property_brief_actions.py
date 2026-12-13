"""Present one pending item after the assistant's documented research.

This module renders recorded data. It does not browse, verify a source, change
the W05, close a pending item, or advance a Gate.
"""
from dataclasses import dataclass, field
from datetime import date
from html import escape
import re
from urllib.parse import quote, urlsplit

ACTION_COLUMNS = ('ID', 'Mode', 'Limitation', 'Copy text')
GUIDE_COLUMNS = ('ID', 'Revision', 'Checked on', 'Sources checked', 'Attempt',
                 'Result', 'Steps', 'Return evidence')
MODES = ('Research', 'External')
COVERAGE_NOTE = 'La ausencia de pendientes registrados no certifica la cobertura del Property Brief.'


@dataclass(frozen=True)
class ActionInfo:
    label: str
    reason: str
    copy: str
    prompt: str
    ready: bool
    guidance: dict = field(default_factory=dict)


def guide_steps(guidance):
    """Keep the documented order; one nonempty line is one step."""
    steps = [re.sub(r'^(?:\d+[.)]|[-*])(?:\s+|$)', '', line.strip())
             for line in guidance.get('Steps', '').splitlines() if line.strip()]
    return [step for step in steps if step]


def _has_iso_date(value):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _has_web_link(value):
    try:
        parsed = urlsplit(value)
        return (parsed.scheme in ('http', 'https') and bool(parsed.hostname)
                and not re.search(r'[\s<>]', value))
    except ValueError:
        return False


def details(row, case, revision, actions, guidance=None):
    mode, reason, copy = actions.get(row['ID'], ('', '', ''))
    guide = dict((guidance or {}).get(row['ID'], {}))
    current = (guide.get('ID') == row['ID']
               and guide.get('Revision') == row['Revision'])
    complete = (current and all(isinstance(guide.get(key), str) and guide[key].strip()
                               for key in GUIDE_COLUMNS)
                and _has_iso_date(guide.get('Checked on', ''))
                and len(guide_steps(guide)) >= 2)
    checked = complete and date.fromisoformat(guide['Checked on']) <= date.today()
    ready = bool(mode == 'External' and reason.strip() and copy.strip()
                 and _has_web_link(row['Link']) and checked)
    if ready:
        label = '🧭 Información por obtener'
        prompt = ''
    else:
        label = '🔎 Investigación de ChatGPT'
        prompt = (
            f"Revisa el expediente {case}, revisión {revision}, pendiente {row['ID']} "
            f"(revisión del pendiente: {row['Revision']}). "
            f"Consulta primero el W05 y los documentos disponibles; después las fuentes oficiales autorizadas. "
            f"Busca esta evidencia: {row['Evidence']}. Próxima acción registrada: {row['Action']}. "
            "Intenta resolver el faltante antes de solicitar intervención de Felipe. "
            "Documenta fuentes, fecha, consulta, resultado y limitación en la copia de trabajo del único W05. "
            "Si sigue bloqueado, prepara un enlace de obtención, pasos detallados, datos exactos para copiar "
            "y la evidencia que debe devolver Felipe. Mantén los estados hasta verificar la evidencia "
            "y registrar la decisión correspondiente."
        )
    return ActionInfo(label, reason, copy, prompt, ready, guide)


def block(value):
    fence = '`' * max(3, 1 + max((len(m) for m in re.findall(r'`+', value)), default=0))
    return f"{fence}text\n{value}\n{fence}"


def _record_markdown(guide):
    labels = (('Checked on', 'Fecha de consulta'), ('Revision', 'Revisión del pendiente'),
              ('Sources checked', 'Fuentes consultadas'), ('Attempt', 'Qué se intentó'),
              ('Result', 'Resultado registrado'))
    return [f'**{label}:** {guide[key]}' for key, label in labels if guide.get(key)]


def action_markdown(row, info):
    """Render one item. Only a complete documented external route asks for help."""
    sections = [f"### {row['ID']} · {row['Missing']}",
                f"**Estado registrado:** {row['Status']} · **Prioridad:** {row['Priority']}",
                f"**Por qué hace falta:** {row['Why']}",
                f"**Evidencia necesaria:** {row['Evidence']}",
                f"**Responsable registrado:** {row['Coordinator']}",
                f'**{info.label}**']
    if info.ready:
        sections.extend(_record_markdown(info.guidance))
        sections.extend((f'**Limitación:** {info.reason}',
                         f"[Abrir fuente](<{row['Link']}>)",
                         '**Instrucciones para obtener la información**',
                         '\n'.join(f'{index}. {step}' for index, step in enumerate(guide_steps(info.guidance), 1)),
                         '**Datos para copiar**', block(info.copy),
                         f"**Qué devolver al expediente:** {info.guidance['Return evidence']}",
                         '¿Puedes compartir la evidencia indicada para este ítem?'))
    else:
        sections.extend(('**Próximo trabajo de ChatGPT**', info.prompt))
        if info.guidance:
            sections.append('**Registro de investigación disponible; aún no habilita una solicitud al usuario.**')
            sections.extend(_record_markdown(info.guidance))
        if info.reason:
            sections.append(f'**Limitación registrada por revisar:** {info.reason}')
        if row['Link']:
            sections.append(f"**Ruta registrada para investigar:** [Abrir fuente](<{row['Link']}>)")
        sections.append('El siguiente paso corresponde a ChatGPT. La guía de intervención debe completarse antes de pedir información a Felipe.')
    return '\n\n'.join(sections)


def _html_fields(row):
    fields = (('Status', 'Estado registrado'), ('Priority', 'Prioridad'),
              ('Why', 'Por qué hace falta'), ('Evidence', 'Evidencia necesaria'),
              ('Coordinator', 'Responsable registrado'))
    return ''.join(f'<dt>{label}</dt><dd>{escape(row[key])}</dd>' for key, label in fields)


def _record_html(guide):
    fields = (('Checked on', 'Fecha de consulta'), ('Revision', 'Revisión del pendiente'),
              ('Sources checked', 'Fuentes consultadas'), ('Attempt', 'Qué se intentó'),
              ('Result', 'Resultado registrado'))
    return '<dl>' + ''.join(f'<dt>{label}</dt><dd>{escape(guide[key])}</dd>'
                           for key, label in fields if guide.get(key)) + '</dl>'


def _active_card(row, info):
    title = f"{row['ID']} · {row['Missing']}"
    source = f'<a href="{escape(row["Link"], quote=True)}">Abrir fuente</a>' if row['Link'] else ''
    if info.ready:
        steps = ''.join(f'<li>{escape(step)}</li>' for step in guide_steps(info.guidance))
        body = (_record_html(info.guidance)
                + f'<p><strong>Limitación:</strong> {escape(info.reason)}</p>'
                + f'<nav>{escape(info.label)} {source}</nav>'
                + f'<h3>Instrucciones para obtener la información</h3><ol>{steps}</ol>'
                + '<h3>Datos para copiar</h3>' + copy_box(info.copy, 'Copiar datos')
                + f'<p><strong>Qué devolver al expediente:</strong> {escape(info.guidance["Return evidence"])}</p>'
                + '<p>¿Puedes compartir la evidencia indicada para este ítem?</p>')
    else:
        body = f'<nav>{escape(info.label)}</nav><h3>Próximo trabajo de ChatGPT</h3><p>{escape(info.prompt)}</p>'
        if info.guidance:
            body += '<h3>Registro disponible; aún no habilita una solicitud al usuario</h3>' + _record_html(info.guidance)
        if info.reason:
            body += f'<p><strong>Limitación registrada por revisar:</strong> {escape(info.reason)}</p>'
        if source:
            body += f'<p>Ruta registrada para investigar: {source}</p>'
        body += '<p>El siguiente paso corresponde a ChatGPT. La guía de intervención debe completarse antes de pedir información a Felipe.</p>'
    return f'<article><h2>{escape(title)}</h2><dl>{_html_fields(row)}</dl>{body}</article>'


def save_panel(path, word_name, meta, active, infos):
    if len(active) != len(infos):
        raise ValueError('Pending items and action details must have the same length')
    card = _active_card(active[0], infos[0]) if active else '<p>No hay pendientes abiertos registrados.</p>'
    inventory = ''
    if active:
        rows = ''.join('<tr>' + ''.join(f'<td>{escape(row[key])}</td>'
                                       for key in ('ID', 'Priority', 'Status', 'Missing')) + '</tr>'
                       for row in active)
        inventory = (f'<details><summary>Inventario registrado · {len(active)} ítems · solo consulta</summary>'
                     '<p>El Word conserva el inventario completo. La gestión se presenta un ítem a la vez.</p>'
                     '<table><thead><tr><th>ID</th><th>Prioridad</th><th>Estado</th><th>Pendiente</th></tr></thead>'
                     f'<tbody>{rows}</tbody></table></details>')
    title = f"{meta['Case']} · {meta['Revision']}"
    path.write_text(f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
body{{font:16px system-ui;margin:2rem auto;padding:0 1rem;max-width:52rem;color:#162f3c;background:#f5f8fa}}
article,details{{background:white;border:1px solid #cedae0;border-radius:.8rem;padding:1rem;margin:1rem 0}}
h2{{font-size:1.15rem}} h3{{font-size:1rem}} dt{{font-weight:600}} dd{{margin:0 0 .6rem;white-space:pre-wrap}} a{{color:#075985}}
nav{{background:#e5f1f7;padding:.6rem;border-radius:.4rem}} nav a{{margin-left:1rem}}
p,li{{overflow-wrap:anywhere}} li{{white-space:pre-wrap}} table{{width:100%;border-collapse:collapse}} th,td{{padding:.5rem;text-align:left;border-bottom:1px solid #cedae0;overflow-wrap:anywhere}}
textarea{{box-sizing:border-box;width:100%;resize:vertical;border:1px solid #9bb0be;border-radius:.6rem;padding:.6rem;color:inherit;background:#f5f8fa}}
button{{padding:.4rem .8rem;margin:.4rem 0}} button:focus-visible,a:focus-visible,summary:focus-visible{{outline:3px solid #075985}}
</style></head><body>
<h1>{escape(title)}</h1><p>G1 · {escape(meta['G1'])} · <a href="{quote(word_name)}">Word e inventario completo</a></p>
<p><strong>{len(active)} pendientes abiertos registrados.</strong> {escape(COVERAGE_NOTE)}</p>
{card}{inventory}
<script>
document.querySelectorAll("button").forEach(button => button.addEventListener("click", async () => {{
  const field = button.parentElement.querySelector("textarea");
  field.select();
  try {{
    if (navigator.clipboard) await navigator.clipboard.writeText(field.value);
    else if (!document.execCommand("copy")) throw new Error();
    button.nextElementSibling.textContent = " Copiado";
  }} catch {{
    button.nextElementSibling.textContent = " Texto seleccionado. Usa Ctrl+C o Cmd+C.";
  }}
}}));
</script></body></html>""", encoding='utf-8')


def copy_box(value, label='Copiar'):
    return (f'<div><textarea readonly rows="5" aria-label="Texto copiable">{escape(value)}</textarea>'
            f'<button type="button">{escape(label)}</button><span role="status"></span></div>')
