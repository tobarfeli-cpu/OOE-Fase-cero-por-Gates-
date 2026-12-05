"""Presentation shared by the G1 Markdown and standalone action panel."""
from html import escape
import re
from urllib.parse import quote

ACTION_COLUMNS = ('ID', 'Mode', 'Limitation', 'Copy text')
MODES = ('Research', 'External')

def details(row, case, revision, actions):
    mode, reason, copy = actions.get(row['ID'], ('', '', ''))
    if not mode:
        reason = 'The W05 has no access route recorded. Check source availability before assigning this item.'
    if mode == 'Research':
        prompt = (
            f"Continúa el expediente {case}, revisión {revision}, pendiente {row['ID']}. "
            f"Ejecuta el próximo paso autorizado: {row['Action']} "
            f"Busca esta evidencia: {row['Evidence']} "
            "Registra el resultado y su fuente. Si queda bloqueado, indica el motivo y la acción concreta."
        )
        label = '🤖 Desarrollar con ChatGPT'
    else:
        prompt = ''
        label = '🔒 Requiere intervención o acceso' if mode else '⚪ Ruta por confirmar'
    return label, reason, copy or row['Action'], prompt

def block(value):
    fence = '`' * max(3, 1 + max((len(m) for m in re.findall(r'`+', value)), default=0))
    return f"{fence}text\n{value}\n{fence}"

def action_markdown(row, info):
    label, reason, copy, prompt = info
    bar = [f'**{label}**']
    if row['Link']:
        bar.append(f"[Abrir fuente](<{row['Link']}>)")
    sections = [' | '.join(bar)]
    if reason:
        sections.append(f'**Motivo de la limitación** — {reason}')
    if prompt:
        sections.extend(('**Solicitud para ChatGPT**',block(prompt)))
    sections.extend(('**Datos para copiar**',block(copy)))
    return '\n\n'.join(sections)

def save_panel(path, word_name, meta, active, infos):
    cards = []
    for row, (label, reason, copy, prompt) in zip(active, infos, strict=True):
        title = f"{row['ID']} · {row['Status']} · {row['Missing']}"
        fields = ''.join(f'<dt>{title}</dt><dd>{escape(row[key])}</dd>' for key,title in
                         [('Why','Motivo'),('Evidence','Evidencia'),('Coordinator','Coordina'),('Action','Próximo paso')])
        link = f' <a href="{escape(row["Link"])}">Abrir fuente</a>' if row['Link'] else ''
        limit = f'<p>{escape(reason)}</p>' if reason else ''
        prompt_box = f'<p>Solicitud para ChatGPT</p>{copy_box(prompt, "Copiar solicitud para ChatGPT")}' if prompt else ''
        cards.append(f'<article><h2>{escape(title)}</h2><dl>{fields}</dl><nav>{escape(label)}{link}</nav>{limit}{prompt_box}<p>Datos para copiar</p>{copy_box(copy)}</article>')
    summary = f"Prioridad · {active[0]['ID']} · {active[0]['Missing']}" if active else 'Sin pendientes abiertos'
    title = f"{meta['Case']} · {meta['Revision']}"
    path.write_text(f"""<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
body{{font:16px system-ui;margin:2rem auto;padding:0 1rem;max-width:52rem;color:#162f3c;background:#f5f8fa}}
article{{background:white;border:1px solid #cedae0;border-radius:.8rem;padding:1rem;margin:1rem 0}}
h2{{font-size:1.15rem}} dt{{font-weight:600}} dd{{margin:0 0 .6rem}} a{{color:#075985}}
nav{{background:#e5f1f7;padding:.6rem;border-radius:.4rem}} nav a{{margin-left:1rem}}
textarea{{box-sizing:border-box;width:100%;resize:vertical;border:1px solid #9bb0be;border-radius:.6rem;padding:.6rem;color:inherit;background:#f5f8fa}}
button{{padding:.4rem .8rem;margin:.4rem 0}} button:focus-visible,a:focus-visible{{outline:3px solid #075985}}
</style>
<h1>{escape(title)}</h1><p>G1 · {escape(meta['G1'])} · <a href="{quote(word_name)}">Word</a></p>
<h2>Inventario antes de cerrar · {len(active)} abiertos</h2><p>{escape(summary)}</p>
{''.join(cards)}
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
</script></html>""",encoding='utf-8')

def copy_box(value, label="Copiar"):
    return (f'<div><textarea readonly rows="3" aria-label="Texto copiable">{escape(value)}</textarea>'
            f'<button type="button">{label}</button><span role="status"></span></div>')
