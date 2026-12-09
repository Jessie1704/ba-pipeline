"""Tests for PlantUML diagrams in Word copies, house templates (.docx) and the URD / User Story templates.
PlantUML itself is replaced by a small fake, so the tests need neither Java nor PlantUML.
Run from the package root:  python -m unittest discover -s tests -v
"""

import os
import re
import shutil
import sys
import tempfile
import textwrap
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_docx import DocxCase, FEATURE, parts  # noqa: E402
from test_install import PACKAGE  # noqa: E402
import ba  # noqa: E402
import diagrams  # noqa: E402
import mddocx  # noqa: E402

DOCS = PACKAGE / "core" / "templates" / "docs"
PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000c8000000640806000000") + b"\x00" * 40  # 200 x 100

FAKE = textwrap.dedent(f"""
    import sys
    from pathlib import Path
    kind = next(a[2:] for a in sys.argv[1:] if a in ("-tsvg", "-tpng"))
    failed = False
    for arg in sys.argv[1:]:
        if not arg.endswith(".puml"):
            continue
        path = Path(arg)
        text = path.read_text(encoding="utf-8")
        if "BROKEN" in text:
            print(f"Error line 2 in file: {{path}}", file=sys.stderr)
            failed = True
            continue
        if kind == "png":
            path.with_suffix(".png").write_bytes({PNG!r})
        else:
            smetana = "smetana" in text
            path.with_suffix(".svg").write_text(f"<svg xmlns='http://www.w3.org/2000/svg' data-smetana='{{smetana}}'/>",
                                                encoding="utf-8")
    sys.exit(1 if failed else 0)
""")

URD = """# User Requirements Document — Expense claims

| Item | Detail |
|------|--------|
| Document | URD-expense-claims |
| Version | 0.2 |
| Review status | Draft |

## 2.1 Use case diagram
```plantuml
@startuml
actor Employee
usecase "Submit claim" as UC1
Employee --> UC1
@enduml
```

## 3.1.2 Activity diagram
```puml
start
:Submit;
stop
```

## 3.1.3 Broken
```plantuml
@startuml
BROKEN
@enduml
```
"""


class FakePlantUML(DocxCase):
    def setUp(self):
        super().setUp()
        self.fake = self.tmp / "fake_plantuml.py"
        self.fake.write_text(FAKE, encoding="utf-8")
        self.patch = mock.patch.object(diagrams, "find_plantuml", return_value=([sys.executable, str(self.fake)], None))
        self.patch.start()
        mock.patch.object(diagrams, "has_graphviz", return_value=False).start()
        self.addCleanup(mock.patch.stopall)
        (self.feature / "docs" / "urd.md").write_text(URD, encoding="utf-8")


class Diagrams(FakePlantUML):
    def test_blocks_are_drawn_as_svg_with_png_and_kept(self):
        code, out = self.ba("export", FEATURE, "--doc", "urd", "--template", "none")
        self.assertEqual(code, 0, out)
        self.assertIn("2/3 diagrams drawn", out)
        self.assertIn("diagram 3", out)
        self.assertIn("PlantUML error at line 2", out)
        files = parts(self.tmp / "exports" / "expense-claims-urd-v0.2.docx")
        doc = files["word/document.xml"]
        self.assertEqual(doc.count("<w:drawing>"), 2)
        self.assertIn("asvg:svgBlip", doc)
        self.assertIn("BROKEN", doc, "a diagram PlantUML could not draw is shown as source")
        self.assertIn("exports/diagrams/expense-claims-urd-v0.2-diagram-01.puml", doc)
        media = [n for n in files if n.startswith("word/media/")]
        self.assertEqual(sorted(Path(n).suffix for n in media), [".png", ".png", ".svg", ".svg"])
        self.assertIn('Extension="svg"', files["[Content_Types].xml"])
        self.assertEqual(files["word/_rels/document.xml.rels"].count("relationships/image"), 4)
        kept = sorted(p.name for p in (self.tmp / "exports" / "diagrams").iterdir())
        self.assertIn("expense-claims-urd-v0.2-diagram-02.puml", kept)
        self.assertIn("expense-claims-urd-v0.2-diagram-02.svg", kept)
        self.assertIn("expense-claims-urd-v0.2-diagram-03.puml", kept, "a broken source is kept to fix it")
        source = (self.tmp / "exports" / "diagrams" / "expense-claims-urd-v0.2-diagram-02.puml").read_text("utf-8")
        self.assertTrue(source.startswith("@startuml") and source.strip().endswith("@enduml"), source)
        self.assertNotIn("smetana", source, "the kept source is the BA's, not the rendering tweak")
        self.assertIn(b"data-smetana='True'", files[next(n for n in media if n.endswith(".svg"))])

    def test_size_is_kept_in_proportion(self):
        media = mddocx.Media()
        xml = mddocx.picture(media, PNG, (2000, 1000))
        cx, cy = map(int, re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', xml).groups())
        self.assertEqual(cx, mddocx.MAX_WIDTH)
        self.assertAlmostEqual(cx / cy, 2, places=2)
        minidom.parseString(f"<r {mddocx.W}>{xml}</r>")

    def test_without_plantuml_the_source_is_shown_and_how_to_install(self):
        self.patch.stop()
        with mock.patch.dict(os.environ, {"BA_PLANTUML": ""}), mock.patch("shutil.which", return_value=None):
            code, out = self.ba("export", FEATURE, "--doc", "urd", "--lang", "vi")
        self.assertEqual(code, 0, out)
        self.assertIn("PlantUML is not installed", out)
        self.assertIn("plantuml.jar", out)
        doc = parts(self.tmp / "exports" / "expense-claims-urd-v0.2.docx")["word/document.xml"]
        self.assertNotIn("<w:drawing>", doc)
        self.assertIn("mã PlantUML", doc)
        self.assertTrue((self.tmp / "exports" / "diagrams" / "expense-claims-urd-v0.2-diagram-01.puml").is_file())

    def test_where_plantuml_is_found(self):
        self.patch.stop()
        with mock.patch.dict(os.environ, {"BA_PLANTUML": str(self.tmp / "nope.jar")}):
            command, why = diagrams.find_plantuml(self.tmp)
        self.assertIsNone(command)
        self.assertIn("no file", why)
        jar = self.tmp / ".ba" / "local" / "tools" / "plantuml.jar"
        jar.parent.mkdir(parents=True)
        jar.write_bytes(b"jar")
        with mock.patch.dict(os.environ, {"BA_PLANTUML": ""}), mock.patch.object(diagrams, "find_java",
                                                                                 return_value="java"):
            command, why = diagrams.find_plantuml(self.tmp)
        self.assertEqual(command[-2:], ["-jar", str(jar)])
        with mock.patch.dict(os.environ, {"BA_PLANTUML": ""}), mock.patch.object(diagrams, "find_java",
                                                                                 return_value=None):
            command, why = diagrams.find_plantuml(self.tmp)
        self.assertIsNone(command)
        self.assertIn("needs Java", why)

    def test_pandoc_gets_the_png_and_auto_prefers_the_builtin_for_svg(self):
        import subprocess
        real, calls = subprocess.run, []

        def run(cmd, **kwargs):
            if cmd[0] == sys.executable:  # the fake PlantUML
                return real(cmd, **kwargs)
            calls.append(Path(cmd[1]).read_text(encoding="utf-8"))
            Path(cmd[cmd.index("-o") + 1]).write_bytes(b"docx")
            return mock.Mock(returncode=0, stderr="")
        with mock.patch("subprocess.run", side_effect=run), mock.patch("shutil.which", return_value="pandoc"):
            code, out = self.ba("export", FEATURE, "--doc", "urd", "--template", "none")
            self.assertEqual(code, 0, out)
            self.assertIn("(builtin", out, "auto keeps the SVG: built-in converter")
            code, out = self.ba("export", FEATURE, "--doc", "urd", "--template", "none", "--engine", "pandoc")
        self.assertEqual(code, 0, out)
        self.assertIn("(pandoc", out)
        self.assertIn("diagram-01.png)", calls[-1])
        self.assertIn("BROKEN", calls[-1], "not drawn: stays as code")


class HouseTemplates(FakePlantUML):
    def test_urd_goes_into_the_neutral_house_template(self):
        code, out = self.ba("export", FEATURE, "--doc", "urd", "--lang", "ja")
        self.assertEqual(code, 0, out)
        self.assertIn("template house.docx", out)
        files = parts(self.tmp / "exports" / "expense-claims-urd-v0.2.docx")
        doc = files["word/document.xml"]
        self.assertNotIn("{{", doc)
        self.assertIn("User Requirements Document — Expense claims", doc)
        self.assertIn("URD-expense-claims", doc)
        self.assertIn("目次", doc)
        self.assertIn("ドラフト", doc)
        self.assertEqual(doc.count("<w:drawing>"), 2)
        self.assertLess(doc.index("目次"), doc.index("Use case diagram"), "the body goes after the contents")
        self.assertIn("0.2", files["word/header1.xml"])
        self.assertIn("ページ", files["word/footer1.xml"])
        self.assertIn("w:updateFields", files["word/settings.xml"])
        self.assertLess(files["word/settings.xml"].index("updateFields"), files["word/settings.xml"].index("w:compat"))
        self.assertIn('Extension="png"', files["[Content_Types].xml"])
        self.assertIn('Target="header1.xml"', files["word/_rels/document.xml.rels"])

    def test_brd_keeps_its_own_cover_unless_the_project_has_a_template(self):
        code, out = self.ba("export", FEATURE, "--doc", "brd", "--engine", "builtin")
        self.assertEqual(code, 0, out)
        self.assertNotIn("template", out)

    def test_the_project_template_wins_in_the_documents_language(self):
        house = self.tmp / ".ba" / "local" / "templates" / "docs"
        house.mkdir(parents=True)
        self.house(house / "urd.docx", "GENERIC")
        self.house(house / "urd.vi.docx", "ORG-VI {{VERSION}}")
        self.assertEqual(ba.house_template(self.tmp, "docs/urd.md", "vi", mock.Mock(template=None)),
                         house / "urd.vi.docx")
        self.assertEqual(ba.house_template(self.tmp, "docs/urd.md", "en", mock.Mock(template=None)),
                         house / "urd.docx")
        self.assertIsNone(ba.house_template(self.tmp, "docs/urd.md", "en", mock.Mock(template="none")))
        self.assertIn("no template", ba.house_template(self.tmp, "docs/urd.md", "en", mock.Mock(template="x.docx")))
        code, out = self.ba("export", FEATURE, "--doc", "urd", "--lang", "vi")
        self.assertEqual(code, 0, out)
        files = parts(self.tmp / "exports" / "expense-claims-urd-v0.2.docx")
        self.assertIn("ORG-VI 0.2", files["word/document.xml"])
        self.assertIn("LOGO", files["word/header1.xml"], "the template's header stays")
        self.assertIn("word/media/logo.png", files)
        self.assertEqual(files["word/document.xml"].count("<w:drawing>"), 2)
        self.assertNotIn("{{BO", files["word/document.xml"])

    def test_a_template_without_body_marker_gets_the_document_at_its_end(self):
        template = self.tmp / "plain.docx"
        self.house(template, "COVER", body=False)
        code, out = self.ba("export", FEATURE, "--doc", "urd", "--template", str(template))
        self.assertEqual(code, 0, out)
        self.assertIn("no {{BODY}} paragraph", out)
        doc = parts(self.tmp / "exports" / "expense-claims-urd-v0.2.docx")["word/document.xml"]
        self.assertLess(doc.index("COVER"), doc.index("Use case diagram"))
        self.assertLess(doc.index("Use case diagram"), doc.index("<w:sectPr"))

    def house(self, path, cover, body=True):
        """A small organisation template: cover text, a {{BODY}} split over runs as Word does, a header with a logo."""
        w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        marker = ('<w:p><w:r><w:t>{{BO</w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t>DY}}</w:t></w:r></w:p>'
                  if body else "")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/'
                       'package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/>'
                       '<Default Extension="PNG" ContentType="image/png"/></Types>')
            z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document {w}><w:body><w:p><w:r><w:t>{cover}'
                       f'</w:t></w:r></w:p>{marker}<w:sectPr/></w:body></w:document>')
            z.writestr("word/header1.xml", f'<?xml version="1.0"?><w:hdr {w}><w:p><w:r><w:t>LOGO {{{{TITLE}}}}</w:t>'
                       '</w:r></w:p></w:hdr>')
            z.writestr("word/_rels/document.xml.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.'
                       'openxmlformats.org/package/2006/relationships"></Relationships>')
            z.writestr("word/media/logo.png", PNG)
            z.writestr("word/styles.xml", f'<?xml version="1.0"?><w:styles {w}></w:styles>')


class Fields(unittest.TestCase):
    def test_placeholders_split_over_runs(self):
        xml = ('<w:p><w:r><w:t>A {{TI</w:t></w:r><w:r><w:t>TLE}} B {{VERSION}}</w:t></w:r>'
               '<w:r><w:t xml:space="preserve"> {{UNKNOWN}} {{</w:t></w:r><w:r><w:t>DATE}}</w:t></w:r></w:p>')
        out, used = mddocx.replace_fields(xml, {"TITLE": "R&D <x>", "VERSION": "1.0", "DATE": "2026-12-09"})
        text = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", out))
        self.assertEqual(text, "A R&amp;D &lt;x&gt; B 1.0 {{UNKNOWN}} 2026-12-09")
        self.assertEqual(used, {"TITLE", "VERSION", "DATE"})

    def test_headings_move_up_and_lose_numbers_the_template_adds(self):
        md = "# Title\n\n## 3. Functional requirements\n\n### 3.1 Login (UC-01)\n\n#### a. Diagram\n\n## II. Scope\n"
        xml = mddocx.body_xml(md, shift=1, numbered={"Heading1", "Heading3"})
        self.assertIn('<w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t xml:space="preserve">Functional', xml)
        self.assertIn(">3.1 Login (UC-01)<", xml, "Heading2 numbers nothing: the markdown's number stays")
        self.assertIn(">Diagram<", xml)
        self.assertIn(">Scope<", xml)
        unnumbered = mddocx.body_xml("# T\n\n## Document information\n", shift=1, numbered={"Heading1"})
        self.assertIn('<w:numId w:val="0"/>', unnumbered)
        self.assertIn('w:val="Heading2"', mddocx.body_xml("# T\n\n## A\n"), "BA Pipeline's own cover: ## stays Heading2")

    def test_language_codes(self):
        for text, code in (("vi", "vi"), ("Tiếng Việt", "vi"), ("Vietnamese", "vi"), ("ja", "ja"), ("日本語", "ja"),
                           ("Japanese", "ja"), ("Tiếng Nhật", "ja"), ("English", "en"), ("", "en")):
            self.assertEqual(ba.language_code(text), code, text)

    def test_neutral_house_template_is_current_and_neutral(self):
        import house_template
        with tempfile.TemporaryDirectory() as tmp:
            built = Path(tmp) / "house.docx"
            house_template.build(built)
            self.assertEqual(built.read_bytes(), (DOCS / "house.docx").read_bytes(),
                             "templates/docs/house.docx is stale: run python tools/house_template.py")
        files = parts(DOCS / "house.docx")
        self.assertIn("{{BODY}}", files["word/document.xml"])
        self.assertFalse([n for n in files if n.startswith("word/media/")], "no logo in the neutral template")


class Templates(unittest.TestCase):
    def outline(self, path):
        text = path.read_text(encoding="utf-8")
        return [len(h) for h in re.findall(r"(?m)^(#{2,4}) ", text)], len(diagrams.blocks(text))

    def test_language_versions_match(self):
        for doc in ("urd", "user-story"):
            english = self.outline(DOCS / f"{doc}.md")
            self.assertGreaterEqual(english[1], 3, f"{doc}: use case, activity and another diagram")
            for lang in ("vi", "ja"):
                path = DOCS / f"{doc}.{lang}.md"
                self.assertEqual(self.outline(path), english, f"{path.name}: same sections and diagrams as {doc}.md")
                text = path.read_text(encoding="utf-8")
                for row in ("| Document |", "| Version |", "| Review status | Draft · In review · Approved |"):
                    self.assertIn(row, text, f"{path.name} keeps the row the checks read")

    def test_diagram_blocks_are_complete(self):
        for path in list(DOCS.glob("*.md")) + [PACKAGE / "core" / "templates" / "04-model.md",
                                                PACKAGE / "core" / "templates" / "06-ux.md"]:
            for block in diagrams.blocks(path.read_text(encoding="utf-8")):
                self.assertTrue(block.strip().startswith("@startuml") and block.strip().endswith("@enduml"),
                                f"{path.name}: {block[:40]}")

    def test_model_template_uses_plantuml(self):
        for name in ("04-model.md", "06-ux.md"):
            text = (PACKAGE / "core" / "templates" / name).read_text(encoding="utf-8")
            self.assertNotIn("```mermaid", text, name)
            self.assertIn("```plantuml", text, name)

    def test_smetana_only_without_graphviz(self):
        source = diagrams.complete("actor A")
        self.assertIn("!pragma layout smetana", diagrams.for_rendering(source, graphviz=False))
        self.assertEqual(diagrams.for_rendering(source, graphviz=True), source)
        self.assertEqual(diagrams.complete("@startuml\nA -> B\n@enduml"), "@startuml\nA -> B\n@enduml\n")


if __name__ == "__main__":
    unittest.main()
