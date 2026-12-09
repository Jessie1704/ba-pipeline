"""Markdown -> .docx with the Python standard library only (used by `ba export --doc` when pandoc is not used).

Covers what the workflow's documents use: headings, paragraphs, bullet and numbered lists (nested by indent),
pipe tables, block quotes, fenced code (Gherkin, Mermaid source), horizontal rules, and inline **bold**, *italic*,
`code`, ~~strike~~ and [links](url). PlantUML blocks become pictures when they were drawn (tools/diagrams.py): SVG
with a PNG fallback. A reference .docx lends its styles (word/styles.xml): headings, body text and tables then look like
the house template. A house template .docx goes further (fill_template): the document is written into it, so its cover,
logo, headers, footers and table of contents stay; {{FIELD}} placeholders take the document's values and the body goes
where the {{BODY}} paragraph is.
"""

import datetime
import re
import zipfile
from pathlib import Path

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def esc(text):
    text = CONTROL.sub("", str(text))
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# --------------------------------------------------------------------------- inline

INLINE = re.compile(r"(\*\*[^*\n]+?\*\*|__[^_\n]+?__|~~[^~\n]+?~~|`[^`\n]+`|\[[^\]\n]+\]\([^)\s]+\)|"
                    r"(?<![\w*])\*[^*\s][^*\n]*?\*(?![\w*])|(?<![\w_])_[^_\s][^_\n]*?_(?![\w_])|<br\s*/?>)", re.I)


def runs(text, bold=False, italic=False, mono=False):
    """Inline markdown -> <w:r> elements."""
    out = []
    for part in INLINE.split(text or ""):
        if not part:
            continue
        b, i, m, s, t = bold, italic, mono, False, part
        if re.fullmatch(r"<br\s*/?>", part, re.I):
            out.append("<w:r><w:br/></w:r>")
            continue
        if part.startswith(("**", "__")) and len(part) > 4:
            b, t = True, part[2:-2]
        elif part.startswith("~~") and len(part) > 4:
            s, t = True, part[2:-2]
        elif part.startswith("`") and len(part) > 2:
            m, t = True, part[1:-1]
        elif part.startswith("[") and "](" in part:
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            t = label if label == url or url.startswith("#") else f"{label} ({url})"
        elif part[0] in "*_" and part[-1] == part[0] and len(part) > 2:
            i, t = True, part[1:-1]
        # element order follows the schema (rFonts, b, i, strike, shd): Word rejects files that don't
        props = ('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>' if m else "") + \
                ("<w:b/>" if b else "") + ("<w:i/>" if i else "") + ("<w:strike/>" if s else "") + \
                ('<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>' if m else "")
        out.append(f'<w:r>{"<w:rPr>" + props + "</w:rPr>" if props else ""}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>')
    return "".join(out)


def para(text, style=None, bold=False, italic=False, mono=False, indent=None, prefix=""):
    ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + (f'<w:ind w:left="{indent}" w:hanging="300"/>'
                                                              if indent is not None else "")
    lead = f'<w:r><w:t xml:space="preserve">{esc(prefix)}</w:t></w:r>' if prefix else ""
    return f'<w:p>{"<w:pPr>" + ppr + "</w:pPr>" if ppr else ""}{lead}{runs(text, bold, italic, mono)}</w:p>'


def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


# --------------------------------------------------------------------------- blocks

def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, i = [], "", 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if line[i] == "|":
            cells.append(cur.strip())
            cur = ""
        else:
            cur += line[i]
        i += 1
    cells.append(cur.strip())
    return cells


def table(rows):
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    grid = "".join(f'<w:gridCol w:w="{int(9000 / width)}"/>' for _ in range(width))
    xml = [f'<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="5000" w:type="pct"/>'
           f'<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="0" '
           f'w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
    for n, row in enumerate(rows):
        head = n == 0
        xml.append("<w:tr>" + ("<w:trPr><w:tblHeader/></w:trPr>" if head else ""))
        for value in row:
            shade = '<w:shd w:val="clear" w:color="auto" w:fill="D9E2F3"/>' if head else ""
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/>{shade}</w:tcPr>'
                       f'{para(value, style="TableText", bold=head)}</w:tc>')
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    return "".join(xml) + para("")  # Word needs a paragraph between two tables


# --------------------------------------------------------------------------- pictures

R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
IMAGE_REL = R_NS + "/image"
MAX_WIDTH = 6120000   # EMU: 17 cm, the text width of an A4 page with 2 cm margins
MAX_HEIGHT = 8640000  # EMU: 24 cm
EMU_PER_PX = 9525     # 96 dpi


class Media:
    """Pictures a body embeds: word/media/ parts and the relationships that point at them."""

    def __init__(self):
        self.parts = []  # (name under word/, bytes, relationship id)

    def add(self, data, ext):
        n = len(self.parts) + 1
        rid = f"rIdBaPic{n}"
        self.parts.append((f"media/ba-pic-{n}.{ext}", data, rid))
        return rid

    def rels(self):
        return "".join(f'<Relationship Id="{rid}" Type="{IMAGE_REL}" Target="{name}"/>' for name, _, rid in self.parts)

    def extensions(self):
        return sorted({name.rsplit(".", 1)[1] for name, _, _ in self.parts})


CONTENT_TYPES = {"png": "image/png", "svg": "image/svg+xml"}


def picture(media, png, size, svg=None, name="diagram"):
    """A centred paragraph holding the PNG, with the SVG as the picture Word 365 shows (and can convert to shapes)."""
    width, height = (size[0] * EMU_PER_PX, size[1] * EMU_PER_PX)
    scale = min(1.0, MAX_WIDTH / width, MAX_HEIGHT / height) if width and height else 1.0
    cx, cy = int(width * scale), int(height * scale)
    rid_png = media.add(png, "png")
    ext = ""
    if svg:
        rid_svg = media.add(svg, "svg")
        ext = ('<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
               '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" '
               f'r:embed="{rid_svg}"/></a:ext></a:extLst>')
    n = len(media.parts) + 9000
    return ('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
            '<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
            'distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{n}" name="{esc(name)}" descr="{esc(name)}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{n}" name="{esc(name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip xmlns:r="{R_NS}" r:embed="{rid_png}">{ext}</a:blip>'
            '<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            '</wp:inline></w:drawing></w:r></w:p>')


SOURCE_NOTES = {
    "en": ("Diagram (PlantUML source — not drawn: install PlantUML and export again, or paste it into a PlantUML "
           "viewer):", "Source: {file}", "Diagram (Mermaid source — render it with a Mermaid viewer):"),
    "vi": ("Sơ đồ (mã PlantUML — chưa vẽ được: cài PlantUML rồi xuất lại, hoặc dán vào trình xem PlantUML):",
           "Nguồn: {file}", "Sơ đồ (mã Mermaid — xem bằng trình xem Mermaid):"),
    "ja": ("図（PlantUML ソース — 描画されていません：PlantUML をインストールして再エクスポートするか、PlantUML "
           "ビューアに貼り付けてください）：", "ソース：{file}", "図（Mermaid ソース — Mermaid ビューアで表示してください）："),
}


HEADING_NUMBER = re.compile(r"^\s*(?:[IVXLC]+\.|\d+(?:\.\d+)*\.?|[a-z]\.)\s+(?=\S)")


def numbered_headings(template):
    """Heading styles (Heading1…) of a .docx that number themselves (numPr in the style or a style it is based on,
    numId 0 switching it off): the markdown's own numbers ("3.1 …", "II. …", "a. …") are left out of those headings
    so they don't appear twice."""
    with zipfile.ZipFile(template) as z:
        styles = z.read("word/styles.xml").decode("utf-8") if "word/styles.xml" in z.namelist() else ""
    own, based = {}, {}
    for m in re.finditer(r'<w:style [^>]*w:styleId="([^"]+)".*?</w:style>', styles, re.S):
        num = re.search(r'<w:numPr>.*?</w:numPr>|<w:numPr/>', m.group(0), re.S)
        if num:
            own[m.group(1)] = not re.search(r'<w:numId w:val="0"/>', num.group(0)) and "<w:numId" in num.group(0)
        parent = re.search(r'<w:basedOn w:val="([^"]+)"', m.group(0))
        if parent:
            based[m.group(1)] = parent.group(1)

    def numbered(style, depth=0):
        if style in own:
            return own[style]
        return depth < 10 and style in based and numbered(based[style], depth + 1)
    return {f"Heading{n}" for n in range(1, 7) if numbered(f"Heading{n}")}


def body_xml(markdown, skip_first_h1=True, pictures=None, media=None, lang="en", shift=0, numbered=()):
    """Markdown -> body paragraphs. pictures: one entry per PlantUML block (diagrams.render), drawn ones go in media.
    shift: heading levels to move up (1 in a house template: ## is Heading 1, as its table of contents expects);
    numbered: heading styles that number themselves (numbered_headings)."""
    notes = SOURCE_NOTES.get(lang, SOURCE_NOTES["en"])
    diagram = 0
    text = re.sub(r"^---\n.*?\n---\n", "", markdown.replace("\r\n", "\n"), count=1, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = text.split("\n")
    out, buf, i, seen_h1 = [], [], 0, False

    def flush():
        if buf:
            out.append(para(" ".join(s.strip() for s in buf)))
            buf.clear()

    while i < len(lines):
        line = lines[i]
        fence = re.match(r"^\s*(```+|~~~+)\s*([\w-]*)", line)
        if fence:
            flush()
            mark, lang, code = fence.group(1), fence.group(2).lower(), []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(mark):
                code.append(lines[i])
                i += 1
            if lang in ("plantuml", "puml"):
                drawn = pictures[diagram] if pictures and diagram < len(pictures) else None
                diagram += 1
                if drawn and media is not None:
                    out.append(picture(media, drawn["png"], drawn["size"], drawn.get("svg"), drawn.get("source", "")))
                    out.append(para(notes[1].format(file="exports/diagrams/" + drawn["source"]), italic=True))
                    i += 1
                    continue
                out.append(para(notes[0], italic=True))
            if lang == "mermaid":
                out.append(para(notes[2], italic=True))
            for c in code or [""]:
                out.append(para(c, style="Code", mono=True))
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if heading:
            flush()
            level = len(heading.group(1))
            if level == 1 and skip_first_h1 and not seen_h1:
                seen_h1 = True
            else:
                style, text = f"Heading{max(1, level - shift)}", heading.group(2)
                if style in numbered and HEADING_NUMBER.match(text):
                    out.append(para(HEADING_NUMBER.sub("", text), style=style))
                elif style in numbered:  # a heading without a number (Document information…) stays unnumbered
                    out.append(f'<w:p><w:pPr><w:pStyle w:val="{style}"/><w:numPr><w:ilvl w:val="0"/>'
                               f'<w:numId w:val="0"/></w:numPr></w:pPr>{runs(text)}</w:p>')
                else:
                    out.append(para(text, style=style))
            i += 1
            continue
        if (re.match(r"^\s*\|", line) and i + 1 < len(lines)
                and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]) and "-" in lines[i + 1]):
            flush()
            rows = [split_row(line)]
            i += 2
            while i < len(lines) and re.match(r"^\s*\|", lines[i]):
                rows.append(split_row(lines[i]))
                i += 1
            out.append(table(rows))
            continue
        if re.match(r"^\s*>", line):
            flush()
            quote = []
            while i < len(lines) and re.match(r"^\s*>", lines[i]):
                content = re.sub(r"^\s*>\s?", "", lines[i])
                if content.strip():
                    quote.append(content.strip())
                elif quote:
                    out.append(para(" ".join(quote), style="Quote"))
                    quote = []
                i += 1
            if quote:
                out.append(para(" ".join(quote), style="Quote"))
            continue
        item = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)", line)
        if item:
            flush()
            depth = len(item.group(1).replace("\t", "    ")) // 2
            marker = "•" if item.group(2) in "-*+" else item.group(2).rstrip(")").rstrip(".") + "."
            content = [item.group(3)]
            i += 1
            while i < len(lines) and lines[i].strip() and re.match(r"^\s{2,}\S", lines[i]) \
                    and not re.match(r"^\s*([-*+]|\d+[.)])\s+", lines[i]):
                content.append(lines[i].strip())
                i += 1
            box = re.match(r"^\[([ xX])\]\s+(.*)", content[0])
            if box:
                marker, content[0] = ("☑" if box.group(1).strip() else "☐"), box.group(2)
            out.append(para(" ".join(content), style="ListParagraph", indent=360 + 360 * min(depth, 6),
                            prefix=marker + " "))
            continue
        if re.match(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", line):
            flush()
            out.append('<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="999999"/>'
                       '</w:pBdr></w:pPr></w:p>')
            i += 1
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        buf.append(line)
        i += 1
    flush()
    return "".join(out)


def status_xml(rows, banner=None, note=None):
    """The approval state as the log shows it, without title or page break (goes on top of a house template's body)."""
    xml = []
    if banner:
        xml.append(para(banner, style="Banner", bold=True))
    if rows:
        xml.append(table([["Item", "Detail"]] + [[label, value] for label, value in rows]))
    if note:
        xml.append(para(note, italic=True))
    return "".join(xml)


def cover_xml(title, rows, banner=None, note=None):
    xml = [para(title, style="Title")]
    if banner:
        xml.append(para(banner, style="Banner", bold=True))
    if rows:
        xml.append(table([["Item", "Detail"]] + [[label, value] for label, value in rows]))
    if note:
        xml.append(para(note, italic=True))
    xml.append(page_break())
    return "".join(xml)


# --------------------------------------------------------------------------- package

STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W}>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/>
<w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:before="1200" w:after="360"/></w:pPr><w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="44"/></w:rPr></w:style>
""" + "".join(f"""<w:style w:type="paragraph" w:styleId="Heading{n}"><w:name w:val="heading {n}"/><w:basedOn w:val="Normal"/>
<w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="{360 - 40 * n}" w:after="120"/>
<w:outlineLvl w:val="{n - 1}"/></w:pPr><w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="{36 - 4 * n}"/></w:rPr></w:style>
""" for n in range(1, 7)) + """<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/><w:basedOn w:val="Normal"/>
<w:pPr><w:pBdr><w:left w:val="single" w:sz="12" w:space="8" w:color="A6A6A6"/></w:pBdr><w:ind w:left="567"/></w:pPr>
<w:rPr><w:i/><w:color w:val="404040"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:basedOn w:val="Normal"/>
<w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:sz w:val="18"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:after="60"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="20" w:after="20"/></w:pPr><w:rPr><w:sz w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Banner"><w:name w:val="Banner"/><w:basedOn w:val="Normal"/>
<w:pPr><w:shd w:val="clear" w:color="auto" w:fill="FFF2CC"/><w:spacing w:before="120" w:after="240"/></w:pPr>
<w:rPr><w:color w:val="7F6000"/></w:rPr></w:style>
<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders>
<w:top w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/><w:left w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/>
<w:bottom w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/><w:right w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/>
<w:insideH w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/>
</w:tblBorders><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>"""

# Styles this module uses that a house template may lack: added to a reference's styles so nothing falls back oddly.
OWN_STYLES = ("Code", "TableText", "Banner", "ListParagraph", "Quote", "TableGrid", "Title") + tuple(f"Heading{n}" for n in range(1, 7))


def merged_styles(reference):
    """The reference .docx's styles, plus any style this module uses that the reference doesn't define."""
    with zipfile.ZipFile(reference) as z:
        theirs = z.read("word/styles.xml").decode("utf-8")
    missing = [s for s in OWN_STYLES if f'w:styleId="{s}"' not in theirs]
    extra = "".join(m.group(0) for m in re.finditer(r'<w:style [^>]*w:styleId="([^"]+)".*?</w:style>', STYLES, re.S)
                    if m.group(1) in missing)
    return theirs.replace("</w:styles>", extra + "</w:styles>"), missing


def write_docx(path, title, body, cover="", reference=None, author="BA Pipeline", media=None):
    """Write a .docx: cover + body (both WordprocessingML fragments). Returns the styles missing from the reference."""
    styles, missing = (merged_styles(reference) if reference else (STYLES, []))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W}><w:body>{cover}{body}'
                '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" '
                'w:left="1134" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>')
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>' + "".join(
            f'<Default Extension="{ext}" ContentType="{CONTENT_TYPES[ext]}"/>' for ext in (media.extensions() if media else []))
        + '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.'
        'wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
        'wordprocessingml.styles+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '</Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" '
        'Target="docProps/core.xml"/></Relationships>',
        "word/_rels/document.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>' + (media.rels() if media else "") + '</Relationships>',
        "word/styles.xml": styles,
        "word/document.xml": document,
        "docProps/core.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:title>{esc(title)}</dc:title><dc:creator>{esc(author)}</dc:creator>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created></cp:coreProperties>',
    }
    for name, data, _ in (media.parts if media else []):
        files["word/" + name] = data
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
    return missing


# --------------------------------------------------------------------------- house template (.docx) filling

FIELD = re.compile(r"\{\{\s*([A-Z][A-Z0-9_]*)\s*\}\}")
TEXT_RUN = re.compile(r"(<w:t(?:\s[^>]*)?>)([^<]*)(</w:t>)")
BODY_MARK = "BA-PIPELINE-BODY-HERE"


def unesc(text):
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'") \
        .replace("&amp;", "&")


def replace_fields(xml, fields):
    """{{NAME}} placeholders -> values, also when Word split a placeholder over several runs. Unknown names stay."""
    found = list(TEXT_RUN.finditer(xml))
    texts = [unesc(m.group(2)) for m in found]
    starts, full = [], ""
    for t in texts:
        starts.append(len(full))
        full += t
    owner = [k for k, t in enumerate(texts) for _ in t]
    hits = [m for m in FIELD.finditer(full) if m.group(1) in fields]
    if not hits:
        return xml, set()
    for m in reversed(hits):
        a, b = m.start(), m.end()
        first, last = owner[a], owner[b - 1]
        value = str(fields[m.group(1)])
        if first == last:
            t = texts[first]
            texts[first] = t[:a - starts[first]] + value + t[b - starts[first]:]
        else:
            texts[first] = texts[first][:a - starts[first]] + value
            for k in range(first + 1, last):
                texts[k] = ""
            texts[last] = texts[last][b - starts[last]:]
    out, pos = [], 0
    for m, t in zip(found, texts):
        tag = m.group(1) if "xml:space" in m.group(1) else m.group(1)[:-1] + ' xml:space="preserve">'
        out += [xml[pos:m.start()], tag, esc(t), m.group(3)]
        pos = m.end()
    out.append(xml[pos:])
    return "".join(out), {m.group(1) for m in hits}


def paragraph_around(xml, index):
    """(start, end) of the innermost <w:p> holding the character at index."""
    start = max(xml.rfind("<w:p>", 0, index), xml.rfind("<w:p ", 0, index))
    end = xml.find("</w:p>", index)
    return (start, end + len("</w:p>")) if start >= 0 and end >= 0 else (None, None)


# CT_Settings is a sequence: updateFields goes before the first of these that the file has (Word rejects other orders)
AFTER_UPDATE_FIELDS = ("w:hdrShapeDefaults", "w:footnotePr", "w:endnotePr", "w:compat", "w:docVars", "w:rsids",
                       "m:mathPr", "w:attachedSchema", "w:themeFontLang", "w:clrSchemeMapping",
                       "w:doNotIncludeSubdocsInStats", "w:doNotAutoCompressPictures", "w:forceUpgrade", "w:captions",
                       "w:readModeInkLockDown", "w:smartTagType", "sl:schemaLibrary", "w:shapeDefaults",
                       "w:doNotEmbedSmartTags", "w:decimalSymbol", "w:listSeparator")


def with_update_fields(settings):
    """settings.xml asking Word to refresh fields (the table of contents) when the file is opened."""
    spots = [i for i in (settings.find("<" + tag) for tag in AFTER_UPDATE_FIELDS) if i >= 0]
    cut = min(spots) if spots else settings.rfind("</w:settings>")
    return settings[:cut] + '<w:updateFields w:val="true"/>' + settings[cut:] if cut >= 0 else settings


def fill_template(template, path, body, fields, media=None, author="BA Pipeline"):
    """Write the document into a house template .docx. The body replaces the paragraph that holds {{BODY}} (or goes at
    the end when there is none); {{FIELD}} placeholders in the document, headers and footers take `fields`. The
    template's cover, logos, headers, footers, page setup and table of contents stay as they are; Word refreshes the
    table of contents when the file is opened. Returns (styles added, notes)."""
    notes = []
    with zipfile.ZipFile(template) as z:
        files = {name: z.read(name) for name in z.namelist()}
    if "word/document.xml" not in files:
        raise ValueError(f"{Path(template).name} is not a Word document")
    values = dict(fields, BODY=BODY_MARK)
    for name in list(files):
        if re.match(r"word/(document|header\d*|footer\d*)\.xml$", name):
            xml, _ = replace_fields(files[name].decode("utf-8"), values if name == "word/document.xml" else fields)
            files[name] = xml.encode("utf-8")
    document = files["word/document.xml"].decode("utf-8")
    mark = document.find(BODY_MARK)
    start, end = paragraph_around(document, mark) if mark >= 0 else (None, None)
    if start is None:
        cut = document.rfind("<w:sectPr")
        cut = cut if cut >= 0 else document.rfind("</w:body>")
        document = document[:cut] + body + document[cut:]
        notes.append("the template has no {{BODY}} paragraph - the document was added at its end")
    else:
        document = document[:start] + body + document[end:]
    files["word/document.xml"] = document.encode("utf-8")
    styles, missing = STYLES, []
    if "word/styles.xml" in files:
        styles, missing = merged_styles(template)
    files["word/styles.xml"] = styles.encode("utf-8")
    if media and media.parts:
        rels = files.get("word/_rels/document.xml.rels", b"").decode("utf-8")
        files["word/_rels/document.xml.rels"] = rels.replace("</Relationships>", media.rels() + "</Relationships>") \
            .encode("utf-8")
        types = files["[Content_Types].xml"].decode("utf-8")
        for ext in media.extensions():
            if not re.search(rf'Extension="{ext}"', types, re.I):
                types = types.replace("</Types>", f'<Default Extension="{ext}" ContentType="{CONTENT_TYPES[ext]}"/></Types>')
        files["[Content_Types].xml"] = types.encode("utf-8")
        for name, data, _ in media.parts:
            files["word/" + name] = data
    if "TOC" in document and "word/settings.xml" in files:
        settings = files["word/settings.xml"].decode("utf-8")
        if "w:updateFields" not in settings:
            settings = with_update_fields(settings)
            files["word/settings.xml"] = settings.encode("utf-8")
    if "docProps/core.xml" in files and fields.get("TITLE"):
        core = files["docProps/core.xml"].decode("utf-8")
        core = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>", f"<dc:title>{esc(fields['TITLE'])}</dc:title>", core)
        files["docProps/core.xml"] = core.encode("utf-8")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
    return missing, notes
