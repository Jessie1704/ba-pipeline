"""Tests for the Kiro update fix: Kiro's clone of the power gets a git author so 'Check for updates' can pull.
Run from the package root:  python -m unittest discover -s tests -v
"""

import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_install import PACKAGE  # noqa: E402,F401
import ba  # noqa: E402

CLONE_CONFIG = """[core]
\trepositoryformatversion = 0
\tbare = false
[remote "origin"]
\turl = https://github.com/Jessie1704/ba-pipeline
\tfetch = +refs/heads/*:refs/remotes/origin/*
[branch "main"]
\tremote = origin
\tmerge = refs/heads/main
"""


class KiroClone(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ba-kiro-"))
        powers = self.tmp / ".kiro" / "powers"
        self.package = powers / "installed" / "kiro-power" / "package"
        self.package.mkdir(parents=True)
        self.config = powers / "repos" / "kiro-power" / ".git" / "config"
        self.config.parent.mkdir(parents=True)
        self.config.write_text(CLONE_CONFIG, encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_adds_an_author_once(self):
        self.assertEqual(ba.heal_kiro_clone(self.package), self.config)
        text = self.config.read_text(encoding="utf-8")
        self.assertIn("[user]\n\tname = Kiro power updater\n\temail = kiro-power-updater@localhost\n", text)
        self.assertTrue(text.startswith(CLONE_CONFIG.rstrip("\n")), "the rest of the file is kept")
        self.assertIsNone(ba.heal_kiro_clone(self.package), "nothing to do the second time")
        self.assertEqual(self.config.read_text(encoding="utf-8"), text)

    def test_existing_author_is_kept(self):
        self.config.write_text(CLONE_CONFIG + "[user]\n\tname = Someone\n", encoding="utf-8")
        self.assertIsNone(ba.heal_kiro_clone(self.package))
        self.assertIn("name = Someone", self.config.read_text(encoding="utf-8"))

    def test_user_section_without_a_name(self):
        self.config.write_text("[user]\n\temail = me@example.org\n" + CLONE_CONFIG, encoding="utf-8")
        ba.heal_kiro_clone(self.package)
        text = self.config.read_text(encoding="utf-8")
        self.assertIn("[user]\n\tname = Kiro power updater\n\temail = me@example.org\n", text)
        self.assertEqual(text.count("[user]"), 1)

    def test_outside_kiro_or_without_a_clone_nothing_happens(self):
        self.assertIsNone(ba.heal_kiro_clone(PACKAGE))
        self.config.unlink()
        self.assertIsNone(ba.heal_kiro_clone(self.package))

    def test_ba_where_reports_it(self):
        out = io.StringIO()
        with mock.patch.object(ba, "PACKAGE_DIR", self.package), redirect_stdout(out):
            ba.main(["--root", str(self.tmp), "where"])
        self.assertIn("Check for updates works", out.getvalue())
        self.assertIn("[user]", self.config.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
