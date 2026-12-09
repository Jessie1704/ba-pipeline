#!/usr/bin/env python3
"""Build the neutral house template core/templates/docs/house.docx (no organisation's name, logo or wording).

  python tools/house_template.py [--out core/templates/docs/house.docx]

`ba export --doc urd|user-story` writes the document into it: a cover with the document's title, number, version, status
and date, a table of contents that Word refreshes when the file opens, the body where {{BODY}} is, and a header and
footer with the title, version and page number. An organisation's own template works the same way: put {{BODY}} (and
any of {{TITLE}} {{DOCUMENT}} {{VERSION}} {{STATUS}} {{DATE}} {{FEATURE}} {{SOURCE}} {{CONTENTS}} {{PAGE}}) in it
and save it as .ba/local/templates/docs/<doc>[.<lang>].docx - see core/templates/docs/README.md.
"""

import argparse
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mddocx  # noqa: E402

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def p(text, style=None, align=None, size=None, bold=False, color=None):
    ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + (f'<w:jc w:val="{align}"/>' if align else "")
    rpr = ("<w:b/>" if bold else "") + (f'<w:color w:val="{color}"/>' if color else "") + \
          (f'<w:sz w:val="{size}"/>' if size else "")
    return (f'<w:p>{"<w:pPr>" + ppr + "</w:pPr>" if ppr else ""}<w:r>{"<w:rPr>" + rpr + "</w:rPr>" if rpr else ""}'
            f'<w:t xml:space="preserve">{text}</w:t></w:r></w:p>')


def field(instruction, shown=""):
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve"> {instruction} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:t xml:space="preserve">{shown}</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')


def build(out):
    cover = "".join([
        p("", size=24), p("", size=24), p("", size=24),
        p("{{TITLE}}", align="center", size=48, bold=True, color="1F3864"),
        p("{{DOCUMENT}}", align="center", size=28, color="404040"),
        p("", size=24),
        p("{{VERSION}} · {{DATE}}", align="center", size=24),
        p("{{STATUS}}", align="center", size=22, color="7F6000"),
        mddocx.page_break(),
    ])
    toc = (p("{{CONTENTS}}", style="TOCHeading") +
           '<w:p>' + field('TOC \\o "1-3" \\h \\z \\u', "—") + '</w:p>' + mddocx.page_break())
    body = p("{{BODY}}")
    sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdHeader"/>'
            '<w:footerReference w:type="default" r:id="rIdFooter"/>'
            '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" '
            'w:header="567" w:footer="567" w:gutter="0"/><w:titlePg/></w:sectPr>')
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {NS}><w:body>'
                f'{cover}{toc}{body}{sect}</w:body></w:document>')
    border = '<w:pBdr><w:{side} w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/></w:pBdr>'
    header = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {NS}><w:p><w:pPr>'
              f'{border.format(side="bottom")}<w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:color w:val="595959"/>'
              '<w:sz w:val="16"/></w:rPr><w:t xml:space="preserve">{{TITLE}} · {{DOCUMENT}} · {{VERSION}}</w:t></w:r>'
              '</w:p></w:hdr>')
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {NS}><w:p><w:pPr>'
              f'{border.format(side="top")}<w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:sz w:val="16"/></w:rPr>'
              '<w:t xml:space="preserve">{{PAGE}} </w:t></w:r>' + field("PAGE", "1") + '</w:p></w:ftr>')
    toc_styles = (
        '<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:pPr><w:spacing w:before="240" w:after="240"/></w:pPr><w:rPr><w:b/>'
        '<w:color w:val="1F3864"/><w:sz w:val="32"/></w:rPr></w:style>' + "".join(
            f'<w:style w:type="paragraph" w:styleId="TOC{n}"><w:name w:val="toc {n}"/><w:basedOn w:val="Normal"/>'
            f'<w:next w:val="Normal"/><w:pPr><w:spacing w:after="60"/><w:ind w:left="{(n - 1) * 220}"/></w:pPr>'
            '</w:style>' for n in (1, 2, 3)))
    styles = mddocx.STYLES.replace("</w:styles>", toc_styles + "</w:styles>")
    settings = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings {NS}>'
                '<w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" '
                'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
    ct = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        f'<Override PartName="/word/document.xml" ContentType="{ct}.document.main+xml"/>'
        f'<Override PartName="/word/styles.xml" ContentType="{ct}.styles+xml"/>'
        f'<Override PartName="/word/settings.xml" ContentType="{ct}.settings+xml"/>'
        f'<Override PartName="/word/header1.xml" ContentType="{ct}.header+xml"/>'
        f'<Override PartName="/word/footer1.xml" ContentType="{ct}.footer+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '</Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{REL}/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/'
        'core-properties" Target="docProps/core.xml"/></Relationships>',
        "word/_rels/document.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rIdStyles" Type="{REL}/styles" Target="styles.xml"/>'
        f'<Relationship Id="rIdSettings" Type="{REL}/settings" Target="settings.xml"/>'
        f'<Relationship Id="rIdHeader" Type="{REL}/header" Target="header1.xml"/>'
        f'<Relationship Id="rIdFooter" Type="{REL}/footer" Target="footer1.xml"/></Relationships>',
        "word/document.xml": document,
        "word/styles.xml": styles,
        "word/settings.xml": settings,
        "word/header1.xml": header,
        "word/footer1.xml": footer,
        "docProps/core.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{{TITLE}}</dc:title>'
        '<dc:creator>BA Pipeline</dc:creator></cp:coreProperties>',
    }
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # same bytes on every build
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, content)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "core" / "templates" / "docs"
                                             / "house.docx"))
    out = parser.parse_args().out
    build(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
