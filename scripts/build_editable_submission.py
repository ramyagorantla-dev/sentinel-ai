"""Create editable DOCX/PPTX submission files using only Python's standard library."""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'submission'
EMU = 914400


def clean_inline(text: str) -> str:
    text = re.sub(r'\[([^]]+)\]\((https?://[^)]+)\)', r'\1 (\2)', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\1', text)
    return text.replace('`', '')


def xtext(text: str) -> str:
    return escape(clean_inline(text), {'"': '&quot;'})


def docx_paragraph(text: str = '', style: str = 'Normal', *, bullet=False) -> str:
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>'
    if bullet:
        ppr = '<w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>'
    return f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{xtext(text)}</w:t></w:r></w:p>'


def docx_table(rows: list[list[str]]) -> str:
    if not rows:
        return ''
    columns = max(len(row) for row in rows)
    grid = ''.join('<w:gridCol w:w="{}"/>'.format(9000 // columns) for _ in range(columns))
    content = []
    for ri, row in enumerate(rows):
        cells = []
        for ci in range(columns):
            value = row[ci] if ci < len(row) else ''
            fill = 'FFF1E6' if ri == 0 else 'FFFFFF'
            bold = '<w:b/>' if ri == 0 else ''
            cells.append(f'<w:tc><w:tcPr><w:tcW w:w="{9000 // columns}" w:type="dxa"/><w:shd w:fill="{fill}"/></w:tcPr><w:p><w:pPr/><w:r><w:rPr>{bold}</w:rPr><w:t xml:space="preserve">{xtext(value)}</w:t></w:r></w:p></w:tc>')
        content.append('<w:tr>' + ''.join(cells) + '</w:tr>')
    return '<w:tbl><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:color="E2E8F0"/><w:left w:val="single" w:sz="4" w:color="E2E8F0"/><w:bottom w:val="single" w:sz="4" w:color="E2E8F0"/><w:right w:val="single" w:sz="4" w:color="E2E8F0"/><w:insideH w:val="single" w:sz="4" w:color="E2E8F0"/><w:insideV w:val="single" w:sz="4" w:color="E2E8F0"/></w:tblBorders></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(content)}</w:tbl>'


def build_docx() -> Path:
    lines = (ROOT / 'docs/final_project_paper.md').read_text(encoding='utf-8').splitlines()
    body = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('|'):
            raw = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                raw.append([v.strip() for v in lines[i].strip().strip('|').split('|')])
                i += 1
            table = [row for row in raw if not all(re.fullmatch(r':?-{2,}:?', v or '-') for v in row)]
            body.append(docx_table(table))
            continue
        if line.startswith('# '):
            body.append(docx_paragraph(line[2:], 'Title'))
        elif line.startswith('### '):
            body.append(docx_paragraph(line[4:], 'Heading2'))
        elif line.startswith('## '):
            body.append(docx_paragraph(line[3:], 'Heading1'))
        elif re.match(r'^[-*] ', line):
            body.append(docx_paragraph(line[2:], bullet=True))
        elif re.match(r'^\d+\. ', line):
            body.append(docx_paragraph(re.sub(r'^\d+\.\s*', '', line), bullet=True))
        else:
            body.append(docx_paragraph(line))
        i += 1

    document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{''.join(body)}<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080"/></w:sectPr></w:body></w:document>'''
    styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="20"/><w:color w:val="172033"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="300" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:rPr><w:b/><w:sz w:val="36"/><w:color w:val="172033"/></w:rPr><w:pPr><w:spacing w:after="320"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:rPr><w:b/><w:sz w:val="28"/><w:color w:val="F97316"/></w:rPr><w:pPr><w:keepNext/><w:spacing w:before="300" w:after="140"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="172033"/></w:rPr><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="100"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="480" w:hanging="240"/></w:pPr></w:style>
</w:styles>'''
    numbering = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="480" w:hanging="240"/></w:pPr></w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>'''
    entries = {
        '[Content_Types].xml': '''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/></Types>''',
        '_rels/.rels': '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>''',
        'word/document.xml': document,
        'word/styles.xml': styles,
        'word/numbering.xml': numbering,
        'word/_rels/document.xml.rels': '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/></Relationships>''',
    }
    out = OUT / 'Final_Project_Paper.docx'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, value in entries.items():
            z.writestr(name, value)
    return out


def xml_text(text: str) -> str:
    return escape(clean_inline(text))


def shape(shape_id: int, name: str, x: float, y: float, w: float, h: float, text: str = '', *,
          font_size=1800, color='172033', bold=False, fill=None, bullet=False, align='l') -> str:
    x, y, w, h = [round(v * EMU) for v in (x, y, w, h)]
    solid = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
    line = '<a:ln><a:noFill/></a:ln>' if not fill else f'<a:ln><a:solidFill><a:srgbClr val="{fill}"/></a:solidFill></a:ln>'
    if text:
        paras = []
        for row in text.split('\n'):
            bullet_xml = '<a:buChar char="•"/><a:buFont typeface="Aptos"/>' if bullet else '<a:buNone/>'
            para_props = f'<a:pPr algn="{align}" marL="250000" indent="-190000">{bullet_xml}</a:pPr>' if bullet else f'<a:pPr algn="{align}">{bullet_xml}</a:pPr>'
            b = '<a:b/>' if bold else ''
            paras.append(f'<a:p>{para_props}<a:r><a:rPr lang="en-US" sz="{font_size}" dirty="0">{b}<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Aptos"/></a:rPr><a:t>{xml_text(row)}</a:t></a:r><a:endParaRPr lang="en-US" sz="{font_size}"/></a:p>')
        tx = '<p:txBody><a:bodyPr wrap="square" anchor="t" lIns="100000" rIns="80000" tIns="65000" bIns="40000"><a:noAutofit/></a:bodyPr><a:lstStyle/>' + ''.join(paras) + '</p:txBody>'
    else:
        tx = ''
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="{escape(name)}"/><p:cNvSpPr txBox="{1 if text else 0}"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{solid}{line}</p:spPr>{tx}</p:sp>'


def parse_slides() -> list[tuple[str, list[str]]]:
    lines = (ROOT / 'docs/presentation_slides.md').read_text(encoding='utf-8').splitlines()
    slides = []
    title = ''
    bullets = []
    for line in lines:
        line = line.strip()
        if line.startswith('## '):
            if title:
                slides.append((title, bullets))
            title, bullets = re.sub(r'^##\s+\d+\.\s*', '', line), []
        elif line.startswith('- '):
            bullets.append(clean_inline(line[2:]))
    if title:
        slides.append((title, bullets))
    return slides


def build_pptx() -> Path:
    slides = parse_slides()
    content_overrides = ''.join(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(1, len(slides) + 1))
    ids = ''.join(f'<p:sldId id="{255+i}" r:id="rId{i+1}"/>' for i in range(len(slides)))
    rel_slides = ''.join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>' for i in range(1, len(slides) + 1))
    entries = {
        '[Content_Types].xml': f'''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/><Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/><Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/><Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>{content_overrides}</Types>''',
        '_rels/.rels': '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/></Relationships>''',
        'ppt/presentation.xml': f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId{len(slides)+1}"/></p:sldMasterIdLst><p:sldIdLst>{ids}</p:sldIdLst><p:sldSz cx="12192000" cy="6858000" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>''',
        'ppt/_rels/presentation.xml.rels': f'''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rel_slides}<Relationship Id="rId{len(slides)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/></Relationships>''',
        'ppt/slideMasters/slideMaster1.xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="1" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>''',
        'ppt/slideMasters/_rels/slideMaster1.xml.rels': '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/></Relationships>''',
        'ppt/slideLayouts/slideLayout1.xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1"><p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>''',
        'ppt/slideLayouts/_rels/slideLayout1.xml.rels': '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>''',
        'ppt/theme/theme1.xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Sentinel Light"><a:themeElements><a:clrScheme name="Sentinel"><a:dk1><a:srgbClr val="172033"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="334155"/></a:dk2><a:lt2><a:srgbClr val="F8FAFC"/></a:lt2><a:accent1><a:srgbClr val="F97316"/></a:accent1><a:accent2><a:srgbClr val="0EA5E9"/></a:accent2><a:accent3><a:srgbClr val="22C55E"/></a:accent3><a:accent4><a:srgbClr val="EF4444"/></a:accent4><a:accent5><a:srgbClr val="64748B"/></a:accent5><a:accent6><a:srgbClr val="FDBA74"/></a:accent6><a:hlink><a:srgbClr val="2563EB"/></a:hlink><a:folHlink><a:srgbClr val="7C3AED"/></a:folHlink></a:clrScheme><a:fontScheme name="Aptos"><a:majorFont><a:latin typeface="Aptos Display"/></a:majorFont><a:minorFont><a:latin typeface="Aptos"/></a:minorFont></a:fontScheme><a:fmtScheme name="Sentinel"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle/></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>''',
    }
    for index, (title, bullets) in enumerate(slides, 1):
        shapes = ['<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>']
        shapes.append(shape(2, 'Background', 0, 0, 13.333, 7.5, fill='F8FAFC'))
        shapes.append(shape(3, 'Accent bar', 0.65, 0.62, 0.12, 0.48, fill='F97316'))
        is_title = index == 1
        shapes.append(shape(4, 'Slide title', 0.95 if not is_title else 0.9, 0.48 if not is_title else 1.15, 11.6, 1.0 if not is_title else 1.55, title, font_size=3000 if not is_title else 3800, bold=True, color='172033'))
        if is_title:
            shapes.append(shape(5, 'Project subtitle', 1.0, 3.0, 10.8, 1.4, '\n'.join(bullets[:3]), font_size=2200, color='475569'))
            shapes.append(shape(6, 'Presenter note', 1.0, 5.7, 10.8, 0.45, 'Presenter: add name(s) before presenting', font_size=1400, color='64748B'))
        else:
            body = bullets[:6]
            if len(bullets) > 6:
                body.append('See speaker notes and project paper for additional detail.')
            longest = max([len(b) for b in body] or [1])
            fontsize = 1800 if len(body) <= 5 and longest < 125 else 1600 if longest < 180 else 1400
            shapes.append(shape(5, 'Key points', 1.05, 1.72, 11.2, 4.95, '\n'.join(body), font_size=fontsize, color='334155', bullet=True))
            shapes.append(shape(6, 'Footer', 0.8, 7.08, 11.8, 0.2, f'SENTINEL AI  •  FINAL PROJECT                                                 {index:02d} / {len(slides):02d}', font_size=900, color='94A3B8'))
        slide = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree>{''.join(shapes)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'''
        entries[f'ppt/slides/slide{index}.xml'] = slide
        entries[f'ppt/slides/_rels/slide{index}.xml.rels'] = '''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/></Relationships>'''
    out = OUT / 'Final_Project_Presentation.pptx'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, value in entries.items():
            z.writestr(name, value)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    print('Created editable files:')
    print(build_docx())
    print(build_pptx())
