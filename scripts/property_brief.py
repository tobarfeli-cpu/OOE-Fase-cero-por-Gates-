"""Generate the G1 Word and chat presentation from one read-only W05."""
import argparse
from contextlib import closing
from datetime import date
import os
import re
import shutil
import tempfile
from property_brief_actions import ACTION_COLUMNS, GUIDE_COLUMNS, MODES, action_markdown, details, save_panel
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph
from openpyxl import load_workbook
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / '01_Project_Execution/property_brief/OOE_Property_Brief_Template_EN_V2.1_DRAFT09_TEST_ONLY.docx'
PENDING = ('ID','Status','Priority','Missing','Why','Evidence','Coordinator','Action','Link','Revision')
CODES = ('ID','System','Title','Type','Jurisdiction','Code','Edition','Section','Table',
         'Amendment','Trigger','Applicability','Rationale','Source','Consulted','Instruction',
         'Verification','Controls','DR ID','Evidence ID','Pending ID')
FIGURES = ('Slot','Title','Image','Evidence','Revision','Units','Scale','Link','Condition','Pending ID')
META = ('Case','Revision','Date','Language','Jurisdiction','G1','Address','Scope','Summary')
OUTPUT_SUFFIXES = ('.docx', '.handoff.tsv', '.actions.html', '.chat.md')


def cell_text(value):
    return '' if value is None else str(value).strip()


def design_requirements(book):
    stream = iter(book['Design Requirements'].values)
    header = next(stream, ())
    if len(header) < 9:
        raise ValueError('Design Requirements needs a header with at least nine columns')
    records, locations = {}, {}
    for row_number, row in enumerate(stream, 2):
        if not any(cell_text(value) for value in row):
            continue
        if len(row) < 9 or not cell_text(row[0]):
            raise ValueError(f'Incomplete Design Requirements row {row_number}')
        record = tuple(cell_text(value) for value in row)
        identifier = record[0]
        if identifier in records:
            raise ValueError(
                f'Duplicate Design Requirements ID {identifier}: '
                f'rows {locations[identifier]} and {row_number}'
            )
        records[identifier] = record
        locations[identifier] = row_number
    return records


def code_identifiers(source):
    return set(re.findall(r'(?<![\w-])CODE-[0-9]{2,}(?![\w-])', source))


def output_paths(output):
    return (output,) + tuple(output.with_suffix(suffix) for suffix in OUTPUT_SUFFIXES[1:])


def validate_output_paths(output, protected):
    if output.suffix.lower() != '.docx':
        raise ValueError('The Property Brief output must have a .docx extension')
    for target in output_paths(output):
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise ValueError(f'Output must be a regular file, not a link or directory: {target}')
        for source in protected:
            if (target.resolve() == source.resolve()
                    or (target.exists() and source.exists() and target.samefile(source))):
                raise ValueError(f'Output must not replace an input file: {target}')


def commit_outputs(output, render):
    """Stage the complete set; restore earlier files on a handled publication failure."""
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f'.{output.stem}-', dir=output.parent))
    preserve_staging = False
    try:
        staged_output = staging / output.name
        render(staged_output)
        staged_paths = output_paths(staged_output)
        if not all(path.is_file() and path.stat().st_size for path in staged_paths):
            raise ValueError('The staged Property Brief output set is incomplete')
        targets = output_paths(output)
        backups = {}
        backup_dir = staging / 'previous'
        backup_dir.mkdir()
        for staged, target in zip(staged_paths, targets, strict=True):
            if target.is_symlink() or (target.exists() and not target.is_file()):
                raise ValueError(f'Output must be a regular file: {target}')
            if target.exists():
                backup = backup_dir / target.name
                shutil.copy2(target, backup)
                shutil.copymode(target, staged)
                backups[target] = backup
        published = []
        try:
            for staged, target in zip(staged_paths, targets, strict=True):
                os.replace(staged, target)
                published.append(target)
        except BaseException as error:
            # Keep recoverable originals if a second failure prevents rollback.
            preserve_staging = True
            failures = []
            for target in reversed(published):
                try:
                    if target in backups:
                        os.replace(backups[target], target)
                    else:
                        target.unlink(missing_ok=True)
                except Exception as rollback_error:
                    failures.append(f'{target.name}: {rollback_error}')
            if failures:
                raise RuntimeError(
                    f'Output publication and recovery failed; backups retained at {staging}. '
                    + '; '.join(failures)
                ) from error
            preserve_staging = False
            raise
    finally:
        if not preserve_staging:
            shutil.rmtree(staging, ignore_errors=True)

def rows(book, sheet, columns):
    stream = iter(book[sheet].values)
    if tuple(next(stream)) != columns:
        raise ValueError(f'Unexpected fields in {sheet}')
    return [dict(zip(columns, (cell_text(v) for v in row)))
            for row in stream if any(v is not None for v in row)]

def validate_link(url):
    return not url or (urlsplit(url).scheme in ('http','https') and bool(urlsplit(url).hostname) and not re.search(r'[\s<>]',url))

def hyperlink(p, url, label):
    if not url:
        return
    node = OxmlElement('w:hyperlink')
    node.set(qn('r:id'), p.part.relate_to(
        url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',
        is_external=True))
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    style = OxmlElement('w:rStyle')
    style.set(qn('w:val'), 'Hyperlink')
    props.append(style)
    run.append(props)
    txt = OxmlElement('w:t')
    txt.text = label
    run.append(txt)
    node.append(run)
    p._p.append(node)

def remove(element):
    element.getparent().remove(element)

CHAPTER_ICONS = {
    '1': 'property', '2': 'planning', '3': 'envelope', '4': 'codes',
    '5': 'plans', '6': 'hazard', '7': 'constraints', '8': 'risks', '9': 'sources',
}
SUBSECTION_ICONS = {
    'Jurisdiction and Agency Contacts': 'contacts',
    'Existing Improvements Inventory': 'improvements',
    'Certificate of Occupancy Record': 'occupancy',
    'Evidence checklist and active item': 'evidence',
}
FIGURE_ICONS = {'ENVELOPE': 'envelope', 'PLANS': 'plans', 'MAPS': 'planning'}
STATUS_ICONS = {
    'Open': 'pending', 'Pending': 'pending', 'In progress': 'action', 'Received': 'received',
    'Confirmed': 'verified', 'Conditional': 'hazard', 'Validate': 'review', 'N/A': 'note',
}
FIELD_ICONS = {'Why': 'why', 'Evidence': 'evidence', 'Coordinator': 'contacts', 'Action': 'action'}


def add_emoji(paragraph, name, *, prefix=False):
    run = paragraph.add_run()
    image = run.add_picture(str(TEMPLATE.parent / 'emoji' / f'{name}.png'), width=Pt(12))
    image._inline.docPr.set('descr', name.replace('_', ' '))
    run.add_text(' ')
    if prefix and len(paragraph.runs) > 1:
        paragraph.runs[0]._r.addprevious(run._r)


def add(p, text, style=None, icon=None):
    line = p.insert_paragraph_before(text, style)
    if icon:
        add_emoji(line, icon, prefix=True)
    return line


def status_card(p, label, value, icon):
    line = add(p, '', 'PB Field')
    add_emoji(line, icon)
    line.add_run(label + ' · ').bold = True
    line.add_run(value)


def field_table(anchor, records):
    """Present source fields without shortening their text or splitting rows."""
    table = anchor.part.document.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    table.autofit = False
    section = anchor.part.document.sections[0]
    width = section.page_width - section.left_margin - section.right_margin
    table.columns[0].width = Pt(118)
    table.columns[1].width = width - Pt(118)
    table.rows[0].cells[0].text = 'Field'
    table.rows[0].cells[1].text = 'Recorded information'
    header = OxmlElement('w:tblHeader')
    table.rows[0]._tr.get_or_add_trPr().append(header)
    for label, value, url in records:
        cells = table.add_row().cells
        cells[0].text = label
        if url:
            hyperlink(cells[1].paragraphs[0], url, value or url)
        else:
            cells[1].text = value
    for index, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for column, cell in enumerate(row.cells):
            cell.width = table.columns[column].width
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(3)
                paragraph.paragraph_format.keep_with_next = index < len(table.rows) - 1
                for run in paragraph.runs:
                    run.font.name = 'Arial'
                    run.font.size = Pt(9)
                    run.bold = index == 0
    anchor._p.addprevious(table._tbl)
    return table


def figure(p, row, case_path, section):
    if not row['Image']:
        add(p, f"{row['Title']} · {row['Pending ID']}", 'PB Field', 'pending')
        return
    title = add(p, row['Title'], 'Heading 2', FIGURE_ICONS[row['Slot']])
    title.paragraph_format.keep_with_next = True
    imgpath = (case_path / row['Image']).resolve()
    if not imgpath.is_relative_to(case_path.resolve()):
        raise ValueError('Evidence images must be inside the W05 folder')
    with Image.open(imgpath) as img:
        w, h = img.size
    width = section.page_width - section.left_margin - section.right_margin
    height = section.page_height - section.top_margin - section.bottom_margin - Pt(105)
    drawing = add(p, '')
    drawing.paragraph_format.keep_with_next = True
    drawing.alignment = WD_ALIGN_PARAGRAPH.CENTER
    drawing.add_run().add_picture(str(imgpath), width=int(min(width, height*w/h)))
    caption = add(p, ' · '.join(row[k] for k in ('Evidence','Revision','Units','Scale','Condition') if row[k]), 'PB Field', 'evidence')
    if row['Link']:
        caption.add_run(' · ')
        hyperlink(caption,row['Link'],'Source')

def chart(anchor, measures):
    labels, values, evidence, revisions, units, limitations = zip(*measures)
    if (not all(isinstance(v,(int,float)) and 0 < v <= 100 for v in values)
            or abs(sum(values)-100) > .01 or set(units) != {'%'}
            or not all(evidence + revisions + limitations)):
        raise ValueError('Chart requires positive measured percentages, provenance and limitations')
    canvas = Image.new('RGB',(1050,70),'white')
    draw = ImageDraw.Draw(canvas)
    colors = ('#547A91','#C5913D','#447D67','#6E6593')
    start = 0
    for i,v in enumerate(values):
        end = start + 10*v
        draw.rectangle((round(start),2,round(end)-1,37),fill=colors[i%len(colors)])
        start = end
    data = BytesIO()
    canvas.crop((0,0,1000,40)).save(data,format='PNG')
    data.seek(0)
    p = add(anchor,'','PB Field')
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(data,width=Pt(260))
    legend = add(anchor,'','PB Field')
    for i,(label,value) in enumerate(zip(labels,values)):
        run = legend.add_run(f"{'   ' if i else ''}■ {label} {value:g}%")
        run.font.color.rgb = RGBColor.from_string(colors[i%len(colors)][1:])
    add(anchor,' · '.join(dict.fromkeys(evidence + revisions + limitations)),'PB Field','metrics')


def prepare(meta, template):
    doc = Document(template)
    body = list(doc.element.body)
    for element in body[4:-1]:
        if element.tag == qn('w:p'):
            p = Paragraph(element,doc)
            if p.style.name.startswith('Heading'):
                p.paragraph_format.page_break_before = False
                continue
            if p.text.startswith('{{'):
                continue
        remove(element)
    doc.paragraphs[1].text = f"{meta['Case']} · {meta['Address']}\n{meta['Date']} · {meta['Revision']}"
    remove(doc.paragraphs[3]._p)
    return doc

def generate(w05, output, template=TEMPLATE, pending_id=None):
    validate_output_paths(output, (w05, template))
    with closing(load_workbook(w05,read_only=True)) as book:
        meta = dict(book['PB Issue'].values)
        if set(meta) != set(META) or not all(meta.values()) or meta['Language'] != 'EN':
            raise ValueError('Expected complete PB Issue metadata and the EN template')
        pending = rows(book,'PB Pending',PENDING)
        routes = rows(book,'PB Actions',ACTION_COLUMNS) if 'PB Actions' in book else []
        actions = {}
        pending_ids = {r['ID'] for r in pending}
        for r in routes:
            if (r['ID'] not in pending_ids or r['ID'] in actions or r['Mode'] not in MODES
                    or (r['Mode'] == 'External' and not r['Limitation'])):
                raise ValueError(f"Invalid pending action route: {r['ID']}")
            actions[r['ID']] = (r['Mode'],r['Limitation'],r['Copy text'])

        guidance = {}
        for r in rows(book,'PB Guidance',GUIDE_COLUMNS) if 'PB Guidance' in book else []:
            if r['ID'] not in pending_ids or r['ID'] in guidance:
                raise ValueError(f"Unknown or duplicate PB Guidance ID: {r['ID']}")
            if r['Checked on']:
                try:
                    checked = date.fromisoformat(r['Checked on'])
                except ValueError as error:
                    raise ValueError(f"Invalid PB Guidance date for {r['ID']}; use YYYY-MM-DD") from error
                if checked.isoformat() != r['Checked on']:
                    raise ValueError(f"Invalid PB Guidance date for {r['ID']}; use YYYY-MM-DD")
            guidance[r['ID']] = r

        codes = rows(book,'PB Codes',CODES)
        figures = rows(book,'PB Figures',FIGURES)
        narrative = list(book['PB Narrative'].values)[1:]
        measures = list(book['PB Measures'].values)[1:] if 'PB Measures' in book else []
        history = list(book['PB History'].values)[1:]
        dr = design_requirements(book)
        ar = {str(r[0]) for r in book['AR Checklist'].values if isinstance(r[0],str) and r[0].startswith('AR-')}
        p_controls = {str(r[0]) for r in book['Permit Readiness'].values if r[0]}
    for records in (pending,codes):
        ids = [r['ID'] for r in records]
        prefix = 'PB' if records is pending else 'CODE'
        if not all(re.fullmatch(prefix + r'-[0-9]{2,}', i) for i in ids) or len(ids) != len(set(ids)):
            raise ValueError('Missing or duplicate record ID')
    for r in pending:
        if (r['Status'] not in ('Open','Pending','In progress','Received','Verified','Closed','N/A')
                or r['Priority'] not in ('1','2','3') or not all(r[k] for k in PENDING if k != 'Link')
                or not validate_link(r['Link']) or (r['ID'],r['Revision'],r['Status']) not in {h[:3] for h in history}):
            raise ValueError(f"Incomplete pending record or absent history: {r['ID']}")
    active = sorted((r for r in pending if r['Status'] not in ('Verified','Closed','N/A')),
                    key=lambda r:(r['Priority'],r['ID']))
    active_ids = {r['ID'] for r in active}
    if pending_id is not None and pending_id not in active_ids:
        raise ValueError(f'Chosen pending item is not active: {pending_id}')
    for r in codes:
        if (r['Jurisdiction'] != meta['Jurisdiction'] or not r['Source'] or not validate_link(r['Source'])
                or r['Type'] not in ('Normative','Municipal correction','Design decision')
                or r['Applicability'] not in ('Confirmed','Conditional','Validate','N/A')
                or not all(r[k] for k in CODES[:15] if k not in ('Pending ID',))
                or (r['Applicability'] in ('Conditional','Validate') and r['Pending ID'] not in active_ids)):
            raise ValueError(f"Invalid code record {r['ID']}")
        if r['DR ID'] and r['DR ID'] not in dr:
            raise ValueError(f"Unknown Design Requirements ID {r['DR ID']} for {r['ID']}")
        if r['DR ID'] and r['ID'] not in code_identifiers(dr[r['DR ID']][3]):
            raise ValueError(f"Unlinked design instruction {r['ID']}: no exact CODE reference in {r['DR ID']}")
        if r['DR ID'] and dr[r['DR ID']][4:7] != (r['Instruction'],r['Verification'],r['Controls']):
            raise ValueError(f"Unlinked design instruction {r['ID']}: fields differ from {r['DR ID']}")
        if r['Instruction'] and (not r['Verification'] or not r['Controls'] or r['DR ID'] not in dr
                or not set(r['Controls'].split()) <= ar | p_controls):
            raise ValueError(f"Unlinked design instruction {r['ID']}")
    for f in figures:
        if (not validate_link(f['Link']) or
            (f['Image'] and not all(f[k] for k in ('Evidence','Revision','Units','Scale'))) or
            (not f['Image'] and f['Pending ID'] not in active_ids)):
            raise ValueError(f"Missing figure provenance: {f['Title']}")
    # Validate and prepare the handoff before any output file is written.
    handoff = ['DR ID\tProperty Brief ID\tEvidence\tDesign instruction\tPlanned verification\tControls\tAcceptance evidence\tApplicability']
    for r in codes:
        if r['DR ID']:
            fields = (r['DR ID'],r['ID'],r['Evidence ID'],r['Instruction'],r['Verification'],r['Controls'],dr[r['DR ID']][8],r['Applicability'])
            handoff.append('\t'.join(re.sub(r'[\t\r\n]+',' ',field) for field in fields))
    doc = prepare(meta,template)
    for section in doc.sections:
        if not section.header.is_linked_to_previous:
            section.header.paragraphs[0].runs[0].text = f"ONE O EIGHT CONSULTING  |  PROPERTY BRIEF  |  {meta['Case']}"
        if not section.footer.is_linked_to_previous:
            section.footer.paragraphs[0].runs[0].text = f"{meta['Case']}  |  {meta['Revision']}  |  {meta['Date']}  |  "

    anchors = {p.text[2:-2]:p for p in doc.paragraphs if p.text.startswith('{{')}
    by_heading = {p.text:p for p in doc.paragraphs if p.style.name.startswith('Heading')}
    narrative_cursor = {heading:p._p for heading,p in by_heading.items()}
    for heading, value in narrative:
        line = doc.add_paragraph(value,'PB Field')
        narrative_cursor[heading].addnext(line._p)
        narrative_cursor[heading] = line._p
    for name,p in by_heading.items():
        chapter = name.partition(' | ')[0]
        add_emoji(p, SUBSECTION_ICONS.get(name, CHAPTER_ICONS.get(chapter, 'appendix')), prefix=True)
    add_emoji(doc.paragraphs[0], 'brief', prefix=True)
    add_emoji(doc.paragraphs[2], 'summary', prefix=True)
    executive = anchors['EXEC']
    add(executive,meta['Summary'],icon='note')
    field_table(executive, [(key,cell_text(meta[key]),'') for key in
                           ('Case','Address','Jurisdiction','Scope','Revision','Date')])
    process = add(executive, '', 'PB Field')
    stages = [('evidence','Evidence'), ('brief','Property Brief'), ('handoff','Design Requirements'),
              ('plans','Architectural Design Brief'), ('review','Plan review')]
    for index,(icon,label) in enumerate(stages):
        if index:
            process.add_run('  →  ')
        add_emoji(process, icon)
        process.add_run(label)
    status_card(executive,'G1',meta['G1'],'verified' if meta['G1'].startswith('Released') else 'pending')
    status_card(executive,'Registered open items',str(len(active)),'pending' if active else 'note')
    add(executive,'The registered item count does not certify complete Property Brief content coverage. '
        'Check applicable requirements, evidence and justified N/A items before delivery.','PB Field','review')
    if active:
        status_card(executive,'Next priority',f"{active[0]['ID']} · {active[0]['Missing']}",'priority')
    if measures:
        chart(executive,measures)
    code_anchor = anchors['CODES']
    if not codes:
        add(code_anchor,'Applicable codes remain to be established from project evidence.' if active else 'No code records in this issue.','PB Field')
    last = None
    for r in sorted(codes,key=lambda r:(r['System'],r['ID'])):
        if r['System'] != last:
            add(code_anchor,re.sub(r'^\d+ \| ','',r['System']),'Heading 2','codes')
            last = r['System']
        add(code_anchor,f"{r['ID']} · {r['Title']} · {r['Applicability']}",'PB Record',STATUS_ICONS[r['Applicability']])
        field_table(code_anchor, [(key,r[key],r[key] if key == 'Source' else '')
                                  for key in CODES if key not in ('ID','Title','Applicability')])
    p = anchors['PENDING']
    add(p,'Property Brief Pending Items | Before closing research','Heading 2','pending').paragraph_format.keep_with_next = True
    if not active:
        add(p,'No open Property Brief items are registered. Content coverage still requires review.','PB Field','note')
    presentation = [f"**{meta['Case']} · {meta['Revision']}**",f"**G1:** {meta['G1']}",f"[Word](<{output.name}>)",
                    f"[Barra y textos copiables](<{output.with_suffix('.actions.html').name}>)",
                    f"**Pendientes registrados abiertos: {len(active)}**",
                    'El total cuenta registros; no certifica que el Property Brief esté completo. '
                    'El Word conserva el inventario y el W05 conserva el historial.']
    if not active:
        presentation.append('No hay pendientes abiertos registrados. ChatGPT debe cotejar la cobertura '
                            'de los requisitos aplicables antes de presentar el informe.')
    infos = [details(r,meta['Case'],meta['Revision'],actions,guidance) for r in active]
    for index,(r,info) in enumerate(zip(active,infos,strict=True)):
        label = f"{r['ID']} · {r['Status']} · {r['Missing']}"
        if index == 0:
            label += ' · Next priority'
        add(p,label,'PB Record','priority' if index == 0 else STATUS_ICONS[r['Status']])
        records = [(key,r[key],r[key] if key == 'Link' else '')
                   for key in PENDING if key not in ('ID','Status','Missing')]
        if r['ID'] in actions:
            records.extend(zip(('Route','Access / dependency','Copy text'),actions[r['ID']],('','','')))
        if r['ID'] in guidance:
            records.extend((key,guidance[r['ID']][key],'') for key in GUIDE_COLUMNS if key != 'ID')
        field_table(p,records)
    focus = next((i for i,r in enumerate(active) if r['ID'] == pending_id),0)
    display_order = ([focus] + [i for i in range(len(active)) if i != focus]) if active else []
    display_active = [active[i] for i in display_order]
    display_infos = [infos[i] for i in display_order]
    if display_active:
        presentation.append(action_markdown(display_active[0],display_infos[0]))
    for f in figures:
        figure(anchors[f['Slot']],f,w05.parent,doc.sections[0])
    for anchor in anchors.values():
        remove(anchor._p)
    def render(staged):
        doc.save(staged)
        staged.with_suffix('.handoff.tsv').write_text('\n'.join(handoff)+'\n',encoding='utf-8')
        save_panel(staged.with_suffix('.actions.html'),output.name,meta,display_active,display_infos)
        staged.with_suffix('.chat.md').write_text('\n\n'.join(presentation)+'\n',encoding='utf-8')
    commit_outputs(output, render)

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('w05',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--template',type=Path,default=TEMPLATE)
    cli.add_argument('--pending-id',help='Show one chosen active item without changing its status or priority')
    args = cli.parse_args()
    generate(args.w05,args.output,args.template,args.pending_id)
