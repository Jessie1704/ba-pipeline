"""Tests for `ba export` to Word: the built-in converter, the cover page from the approval log, pandoc when installed.
Run from the package root:  python -m unittest discover -s tests -v
"""

import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest import mock
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_install import PACKAGE  # noqa: E402
import ba  # noqa: E402
import mddocx  # noqa: E402

FEATURE = "expense-claims"


def parts(path):
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.endswith((".xml", ".rels")):
                minidom.parseString(z.read(name))  # every part is well-formed XML
        return {n: z.read(n).decode("utf-8") if n.endswith((".xml", ".rels")) else z.read(n) for n in z.namelist()}


class DocxCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ba-docx-"))
        shutil.copytree(PACKAGE / "examples" / "requirements" / FEATURE, self.tmp / "requirements" / FEATURE)
        self.feature = self.tmp / "requirements" / FEATURE
        (self.feature / "docs").mkdir()
        self.brd = self.feature / "docs" / "brd.md"
        self.write_brd("In review")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_brd(self, status, extra=""):
        text = (PACKAGE / "core" / "templates" / "docs" / "brd.md").read_text(encoding="utf-8")
        text = text.replace("BRD-<slug>", "BRD-expense-claims").replace(
            "| Review status | Draft · In review · Approved |", f"| Review status | {status} |").replace(
            "| Version | 0.1 |", "| Version | 1.0 |")
        self.brd.write_text(text + extra, encoding="utf-8")

    def ba(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ba.main(["--root", str(self.tmp), *argv])
        return code, out.getvalue() + err.getvalue()

    def approve(self, actor="Linh Tran"):
        ba.append_events(ba.audit_log_path(self.tmp, FEATURE), [{
            "type": "approval.recorded", "actor": actor, "feature": FEATURE, "summary": "brd.md v1.0 approved",
            "refs": ["D-043"], "file": "docs/brd.md", "sha256": ba.sha256_file(self.brd)}])

    def document(self, name="expense-claims-brd-v1.0.docx"):
        return parts(self.tmp / "exports" / name)["word/document.xml"]


class Export(DocxCase):
    def test_in_review_document(self):
        code, out = self.ba("export", FEATURE, "--doc", "brd", "--engine", "builtin")
        self.assertEqual(code, 0, out)
        self.assertIn("exports/expense-claims-brd-v1.0.docx", out)
        doc = self.document()
        self.assertIn("IN REVIEW — not approved yet", doc)
        self.assertIn("requirements/expense-claims/docs/brd.md", doc)
        self.assertIn('w:val="Heading2"', doc)
        self.assertIn("<w:tbl>", doc)

    def test_approved_and_then_changed(self):
        self.write_brd("Approved")
        self.approve()
        self.assertEqual(self.ba("export", FEATURE, "--doc", "docs/brd.md", "--engine", "builtin")[0], 0)
        doc = self.document()
        self.assertIn("Approved by Linh Tran on", doc)
        self.assertIn("(D-043)", doc)
        self.assertNotIn("not approved", doc)
        self.write_brd("Approved", extra="\nA late edit.\n")
        self.ba("export", FEATURE, "--doc", "brd", "--engine", "builtin")
        self.assertIn("CHANGED AFTER APPROVAL", self.document())

    def test_approved_without_a_logged_approval(self):
        self.write_brd("Approved")
        self.ba("export", FEATURE, "--doc", "brd", "--engine", "builtin")
        self.assertIn("no approval is logged", self.document())

    def test_vietnamese_cover(self):
        status = self.feature / "_status.md"
        status.write_text(status.read_text(encoding="utf-8").replace(
            "| Stage prompts | on-deviation |", "| Stage prompts | on-deviation |\n| Language | vi |"), encoding="utf-8")
        self.ba("export", FEATURE, "--doc", "brd", "--engine", "builtin")
        doc = self.document()
        self.assertIn("ĐANG REVIEW", doc)
        self.assertIn("Chỉ sửa trên file gốc", doc)

    def test_all_documents_and_errors(self):
        (self.feature / "docs" / "urd.md").write_text("# URD\n\n| Item | Detail |\n|---|---|\n| Review status | Draft |\n",
                                                      encoding="utf-8")
        code, out = self.ba("export", FEATURE, "--docs", "--engine", "builtin")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.tmp / "exports" / "expense-claims-urd.docx").is_file())
        self.assertIn("DRAFT — not approved", self.document("expense-claims-urd.docx"))
        self.assertEqual(self.ba("export", FEATURE, "--docs", "--out", "x.docx")[0], 1)
        code, out = self.ba("export", FEATURE, "--doc", "user-guide")
        self.assertEqual(code, 1)
        self.assertIn("docs/brd.md", out, "lists the documents that exist")

    def test_ad_hoc_draft_without_a_feature(self):
        draft = self.tmp / "adhoc" / "2026-12-03-ba-docs-brd.md"
        draft.parent.mkdir()
        draft.write_text("# BRD draft\n\n> **Ad-hoc draft — not reviewed, not approved.**\n\nText.\n", encoding="utf-8")
        code, out = self.ba("export", "--file", "adhoc/2026-12-03-ba-docs-brd.md", "--engine", "builtin")
        self.assertEqual(code, 0, out)
        self.assertIn("AD-HOC DRAFT", self.document("2026-12-03-ba-docs-brd.docx"))

    def test_excel_is_still_the_default(self):
        code, out = self.ba("export", FEATURE)
        self.assertEqual(code, 0, out)
        self.assertTrue((self.tmp / "exports" / f"{FEATURE}.xlsx").is_file())
        self.assertEqual(self.ba("export")[0], 1)

    def test_house_template_styles(self):
        reference = self.tmp / "house.docx"
        with zipfile.ZipFile(reference, "w") as z:
            z.writestr("word/styles.xml", '<?xml version="1.0"?><w:styles xmlns:w="http://schemas.openxmlformats.org/'
                       'wordprocessingml/2006/main"><w:style w:type="paragraph" w:styleId="Heading1"><w:name '
                       'w:val="HOUSE-H1"/></w:style></w:styles>')
        house = self.tmp / ".ba" / "local" / "templates" / "docs"
        house.mkdir(parents=True)
        shutil.copy(reference, house / "reference.docx")
        code, out = self.ba("export", FEATURE, "--doc", "brd", "--engine", "builtin")
        self.assertEqual(code, 0, out)
        self.assertIn("styles from reference.docx", out)
        styles = parts(self.tmp / "exports" / "expense-claims-brd-v1.0.docx")["word/styles.xml"]
        self.assertIn("HOUSE-H1", styles)
        self.assertIn('w:styleId="Code"', styles, "styles the house template lacks are added")
        self.assertEqual(styles.count('w:styleId="Heading1"'), 1)
        self.assertEqual(self.ba("export", FEATURE, "--doc", "brd", "--reference", "none.docx")[0], 1)


class Pandoc(DocxCase):
    def test_forced_pandoc_missing_fails_and_auto_falls_back(self):
        with mock.patch("shutil.which", return_value=None):
            code, out = self.ba("export", FEATURE, "--doc", "brd", "--engine", "pandoc")
            self.assertEqual(code, 1)
            self.assertIn("pandoc is not installed", out)
            code, out = self.ba("export", FEATURE, "--doc", "brd")
        self.assertEqual(code, 0, out)
        self.assertIn("(builtin)", out)

    def test_pandoc_when_installed(self):
        calls = []

        def run(cmd, **kwargs):
            calls.append((cmd, Path(cmd[1]).read_text(encoding="utf-8")))
            Path(cmd[cmd.index("-o") + 1]).write_bytes(b"docx")
            return mock.Mock(returncode=0, stderr="")
        house = self.tmp / "house.docx"
        house.write_bytes(b"x")
        with mock.patch("shutil.which", return_value="pandoc"), mock.patch("subprocess.run", side_effect=run):
            code, out = self.ba("export", FEATURE, "--doc", "brd", "--reference", str(house))
        self.assertEqual(code, 0, out)
        self.assertIn("(pandoc", out)
        cmd, source = calls[0]
        self.assertIn("--reference-doc", cmd)
        self.assertIn("IN REVIEW", source)
        self.assertNotIn("# Business Requirements Document", source, "the title goes on the cover")

    def test_pandoc_error_falls_back_in_auto(self):
        with mock.patch("shutil.which", return_value="pandoc"), \
                mock.patch("subprocess.run", return_value=mock.Mock(returncode=1, stderr="boom")):
            code, out = self.ba("export", FEATURE, "--doc", "brd")
        self.assertEqual(code, 0, out)
        self.assertIn("used the built-in converter", out)


class Converter(unittest.TestCase):
    def test_inline_and_escaping(self):
        xml = mddocx.body_xml("# Title\n\nA **bold** *it* `code` ~~US-009~~ [site](https://x.y) & <tag> \"q\"\n")
        minidom.parseString(f"<r {mddocx.W}>{xml}</r>")
        self.assertNotIn("Title", xml, "the first H1 is the cover's title")
        for piece in ("<w:b/>", "<w:i/>", "Consolas", "<w:strike/>", "site (https://x.y)", "&amp;", "&lt;tag&gt;"):
            self.assertIn(piece, xml)

    def test_blocks(self):
        md = ("## H\n\n- one\n  - nested\n1. first\n- [x] done\n\n| A | B |\n|---|---|\n| a \\| b | c |\n\n"
              "> quote\n\n```mermaid\ngraph TD\n```\n\n---\n")
        xml = mddocx.body_xml(md, skip_first_h1=False)
        minidom.parseString(f"<r {mddocx.W}>{xml}</r>")
        self.assertIn('w:val="Heading2"', xml)
        self.assertIn('w:left="720"', xml, "a nested item is indented further")
        self.assertIn("1. ", xml)
        self.assertIn("☑", xml)
        self.assertIn("a | b", xml)
        self.assertIn("Mermaid source", xml)
        self.assertIn('w:val="Quote"', xml)
        self.assertIn("<w:pBdr>", xml)


if __name__ == "__main__":
    unittest.main()
