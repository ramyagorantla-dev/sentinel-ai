from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, PageTemplate,
                                PageBreak, Paragraph, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'submission'
ORANGE = colors.HexColor('#f97316')
INK = colors.HexColor('#172033')
MUTED = colors.HexColor('#64748b')
LINE = colors.HexColor('#e5e7eb')


def inline(text: str) -> str:
    text = re.sub(r'\[([^]]+)\]\((https?://[^)]+)\)', r'\1 — \2', text)
    safe = escape(text)
    safe = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', safe)
    safe = re.sub(r'`([^`]+)`', r'<font name="Courier">\1</font>', safe)
    safe = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', safe)
    return safe


class ArchitectureDiagram(Flowable):
    def __init__(self, width=7.0 * inch, height=2.35 * inch):
        super().__init__()
        self.width, self.height = width, height

    def draw(self):
        c = self.canv
        c.saveState()
        c.scale(min(self.width / 600, self.height / 175), min(self.width / 600, self.height / 175))
        boxes = [
            (8, 128, 95, 38, 'Analyst', 'user'),
            (128, 128, 130, 38, 'React / Vite', 'interface'),
            (292, 128, 120, 38, 'FastAPI', 'service'),
            (445, 128, 125, 38, 'Ollama / Qwen', 'local model'),
            (290, 54, 130, 42, 'Tool coordinator', 'plan · execute · observe'),
            (90, 54, 145, 42, 'RAG pipeline', 'chunks · embeddings · retrieval'),
            (465, 54, 125, 42, 'SQLite / Chroma', 'investigations · vectors'),
        ]
        for x1, y1, x2, y2 in [
            (103, 147, 128, 147), (258, 147, 292, 147), (412, 147, 445, 147),
            (352, 128, 352, 96), (290, 75, 235, 75), (420, 75, 465, 75),
        ]:
            c.setStrokeColor(ORANGE); c.setLineWidth(1.4)
            c.line(x1, y1, x2, y2)
            if y1 == y2:
                direction = 1 if x2 > x1 else -1
                c.line(x2, y2, x2 - 5 * direction, y2 + 3)
                c.line(x2, y2, x2 - 5 * direction, y2 - 3)
            else:
                direction = 1 if y2 > y1 else -1
                c.line(x2, y2, x2 - 3, y2 - 5 * direction)
                c.line(x2, y2, x2 + 3, y2 - 5 * direction)
        for x, y, w, h, title, subtitle in boxes:
            c.setFillColor(colors.HexColor('#fff7ed') if title in ('Tool coordinator', 'RAG pipeline') else colors.white)
            c.setStrokeColor(LINE); c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
            c.setFillColor(INK); c.setFont('Helvetica-Bold', 8.4); c.drawCentredString(x + w / 2, y + h - 15, title)
            c.setFillColor(MUTED); c.setFont('Helvetica', 6.7); c.drawCentredString(x + w / 2, y + 7, subtitle)
        c.restoreState()


def paper_styles():
    base = getSampleStyleSheet()
    return {
        'title': ParagraphStyle('PaperTitle', parent=base['Title'], fontName='Helvetica-Bold', fontSize=19, leading=24, textColor=INK, alignment=TA_CENTER, spaceAfter=12),
        'h1': ParagraphStyle('H1x', parent=base['Heading1'], fontSize=15, leading=19, textColor=ORANGE, spaceBefore=14, spaceAfter=7, keepWithNext=True),
        'h2': ParagraphStyle('H2x', parent=base['Heading2'], fontSize=11.5, leading=15, textColor=INK, spaceBefore=10, spaceAfter=5, keepWithNext=True),
        'h3': ParagraphStyle('H3x', parent=base['Heading3'], fontSize=10, leading=13, textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=True),
        'body': ParagraphStyle('Bodyx', parent=base['BodyText'], fontSize=9, leading=13.5, textColor=INK, spaceAfter=6),
        'bullet': ParagraphStyle('Bulletx', parent=base['BodyText'], fontSize=9, leading=13, leftIndent=15, firstLineIndent=-9, textColor=INK, spaceAfter=3),
        'small': ParagraphStyle('Smallx', parent=base['BodyText'], fontSize=7.5, leading=10, textColor=MUTED),
        'table': ParagraphStyle('Tablex', parent=base['BodyText'], fontSize=7.5, leading=10, textColor=INK),
    }


def page_chrome(canvas, doc):
    canvas.saveState()
    w, h = letter
    canvas.setStrokeColor(LINE); canvas.line(.65 * inch, .55 * inch, w - .65 * inch, .55 * inch)
    canvas.setFont('Helvetica', 7); canvas.setFillColor(MUTED)
    canvas.drawString(.65 * inch, .38 * inch, 'SENTINEL AI · FINAL PROJECT')
    canvas.drawRightString(w - .65 * inch, .38 * inch, f'{doc.page}')
    canvas.restoreState()


def render_paper():
    path = ROOT / 'docs' / 'final_project_paper.md'
    text = path.read_text(encoding='utf-8').splitlines()
    styles = paper_styles()
    story = []
    i = 0
    while i < len(text):
        line = text[i].strip()
        if not line:
            i += 1; continue
        if line.startswith('```'):
            i += 1; code = []
            while i < len(text) and not text[i].strip().startswith('```'):
                code.append(text[i]); i += 1
            story.append(Paragraph(inline('\n'.join(code)).replace('\n', '<br/>'), styles['small']))
            i += 1; continue
        if line.startswith('|'):
            raw = []
            while i < len(text) and text[i].strip().startswith('|'):
                raw.append([x.strip() for x in text[i].strip().strip('|').split('|')]); i += 1
            rows = [r for r in raw if not all(re.fullmatch(r':?-{2,}:?', x or '-') for x in r)]
            data = [[Paragraph(inline(x), styles['table']) for x in row] for row in rows]
            widths = [6.95 * inch / len(data[0])] * len(data[0])
            table = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#fff7ed')),
                ('TEXTCOLOR', (0, 0), (-1, 0), INK), ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), .4, LINE), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            story.extend([Spacer(1, 4), table, Spacer(1, 8)])
            continue
        if line.startswith('# '):
            story.append(Paragraph(inline(line[2:]), styles['title']))
        elif line.startswith('## '):
            heading = line[3:]
            story.append(Paragraph(inline(heading), styles['h1']))
            if heading.startswith('3.'):
                story.append(ArchitectureDiagram()); story.append(Spacer(1, 10))
        elif line.startswith('### '):
            story.append(Paragraph(inline(line[4:]), styles['h2']))
        elif line.startswith('- '):
            story.append(Paragraph('• ' + inline(line[2:]), styles['bullet']))
        elif re.match(r'^\d+\.\s', line):
            story.append(Paragraph(inline(line), styles['bullet']))
        else:
            story.append(Paragraph(inline(line), styles['body']))
        i += 1
    OUT.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(OUT / 'Final_Project_Paper.pdf'), pagesize=letter, leftMargin=.78*inch, rightMargin=.78*inch, topMargin=.72*inch, bottomMargin=.72*inch, title='Sentinel AI Final Project Paper', author='Sentinel AI Project Team')
    doc.addPageTemplates(PageTemplate(id='paper', frames=[Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='normal')],onPage=page_chrome))
    doc.build(story)


def render_slides():
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfgen import canvas
    slides=[]; current=None
    for line in (ROOT/'docs'/'presentation_slides.md').read_text(encoding='utf-8').splitlines():
        line=line.strip()
        if line.startswith('## '):
            if current:slides.append(current)
            current={'title':line[3:],'bullets':[]}
        elif line.startswith('- ') and current:
            current['bullets'].append(line[2:])
    if current:slides.append(current)
    W,H=960,540; target=OUT/'Final_Project_Presentation.pdf'; c=canvas.Canvas(str(target),pagesize=(W,H))
    for n,slide in enumerate(slides,1):
        c.setFillColor(colors.HexColor('#f7f8fa'));c.rect(0,0,W,H,fill=1,stroke=0)
        c.setFillColor(ORANGE);c.rect(0,H-11,W,11,fill=1,stroke=0)
        c.setFillColor(INK);c.setFont('Helvetica-Bold',26 if n==1 else 23)
        title_lines=simpleSplit(slide['title'],'Helvetica-Bold',26 if n==1 else 23,W-110)
        y=H-90
        for part in title_lines:c.drawString(60,y,part);y-=32
        c.setStrokeColor(LINE);c.line(60,y-12,W-60,y-12); y-=42
        if n==1:
            c.setFillColor(ORANGE);c.setFont('Helvetica-Bold',17);c.drawString(62,y,'LLM-powered threat investigation and response');y-=42
        for bullet in slide['bullets']:
            cleaned=re.sub(r'\*\*(.+?)\*\*',r'\1',bullet).replace('`','')
            lines=simpleSplit(cleaned,'Helvetica',16,W-145)
            c.setFillColor(ORANGE);c.circle(74,y+5,4,fill=1,stroke=0)
            c.setFillColor(INK);c.setFont('Helvetica',16)
            for j,part in enumerate(lines):c.drawString(92,y,part);y-=23
            y-=15
            if y<75:break
        c.setStrokeColor(LINE);c.line(60,45,W-60,45);c.setFont('Helvetica',9);c.setFillColor(MUTED)
        c.drawString(60,28,'SENTINEL AI · FINAL PROJECT');c.drawRightString(W-60,28,f'{n:02d} / {len(slides):02d}')
        c.showPage()
    c.save()


def create_source_zip():
    archive=OUT/'Sentinel_AI_Source.zip'
    excluded={'node_modules','.venv','dist','.git','__pycache__','.pytest_cache','backend/data','submission'}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for path in ROOT.rglob('*'):
            rel=path.relative_to(ROOT)
            if any(part in excluded for part in rel.parts) or rel.parts[:2]==('backend','data') or path.is_dir() or path.name.startswith('.env'):
                continue
            z.write(path,rel.as_posix())


if __name__=='__main__':
    render_paper();render_slides();create_source_zip()
    print(f'Created submission materials in {OUT}')
