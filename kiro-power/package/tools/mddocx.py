"""Markdown -> .docx with the Python standard library only (used by `ba export --doc` when pandoc is not used).

Covers what the workflow's documents use: headings, paragraphs, bullet and numbered lists (nested by indent),
pipe tables, block quotes, fenced code (Gherkin, Mermaid source), horizontal rules, and inline **bold**, *italic*,
`code`, ~~strike~~ and [links](url). A reference .docx lends its styles (word/styles.xml): headings, body text and
tables then look like the house template. Headers, footers, logos and numbering of a template are not copied.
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


def body_xml(markdown, skip_first_h1=True):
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
            if lang == "mermaid":
                out.append(para("Diagram (Mermaid source — render it with a Mermaid viewer):", italic=True))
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
                out.append(para(heading.group(2), style=f"Heading{level}"))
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


def write_docx(path, title, body, cover="", reference=None, author="BA Pipeline"):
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
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.'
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
        'Target="styles.xml"/></Relationships>',
        "word/styles.xml": styles,
        "word/document.xml": document,
        "docProps/core.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:title>{esc(title)}</dc:title><dc:creator>{esc(author)}</dc:creator>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created></cp:coreProperties>',
    }
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
    return missing
