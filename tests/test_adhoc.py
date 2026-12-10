"""Tests for ad-hoc use (MANUAL §1a): one skill on what the BA gives, no feature, no gates.
Run from the package root:  python -m unittest discover -s tests -v
"""

import datetime
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_install import InstallCase, PACKAGE  # noqa: E402
import adapters  # noqa: E402
import ba  # noqa: E402

GOOD = """# Expense approval — ba-stories (ad-hoc)

> **Ad-hoc draft — not part of a workflow feature; not reviewed, not approved.** Skill: `ba-stories`

## Inputs

| ID | Input | Received |
|----|-------|----------|
| SRC-01 | pasted text — "managers should approve quickly" | 2026-12-03 |

## US-001 Approve a claim

As a line manager, I want to approve a claim, so that the employee is paid (SRC-01).

```gherkin
# AC-001.1
Scenario: approve
  Given a submitted claim
  When the manager approves it
  Then its status is Approved
# AC-001.2
Scenario: reject with a reason
  Given a submitted claim
  When the manager rejects it with a reason
  Then its status is Rejected
# AC-001.3
Scenario: no permission
  Given a claim of another team
  When the manager opens it
  Then the approve action is not shown
```

## Open questions and assumptions

| ID | Question or assumption | Priority / Risk | Who can answer |
|----|------------------------|-----------------|----------------|
| Q-01 | How fast should approval happen? | Important | PO |
| A-01 | One approval level (inferred from SRC-01) | Medium | PO |
"""


class AdhocCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ba-adhoc-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ba(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = ba.main(["--root", str(self.tmp), *argv])
        return code, out.getvalue()

    def config(self, **values):
        (self.tmp / ".ba").mkdir(exist_ok=True)
        (self.tmp / ".ba" / "config.json").write_text(json.dumps({"requirements_dir": "requirements", **values}),
                                                      encoding="utf-8")

    def draft(self, text, rel="adhoc/draft.md"):
        path = self.tmp / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return rel


class AdhocCommand(AdhocCase):
    def test_defaults_with_no_config(self):
        code, out = self.ba("adhoc")
        self.assertEqual(code, 0)
        self.assertIn("usage default: ask", out)
        self.assertIn("ad-hoc: allowed", out)
        self.assertIn("drafts go to: adhoc/", out)

    def test_file_name_from_the_topic(self):
        code, out = self.ba("adhoc", "stories", "--topic", "Duyệt chi phí")
        self.assertEqual(code, 0, out)
        today = datetime.date.today().isoformat()
        self.assertIn(f"file: adhoc/{today}-ba-stories-duyet-chi-phi.md", out)
        self.assertIn("templates/05-stories.md", out)
        self.draft("x", f"adhoc/{today}-ba-stories-duyet-chi-phi.md")
        self.assertIn(f"{today}-ba-stories-duyet-chi-phi-2.md", self.ba("adhoc", "ba-stories", "--topic", "Duyệt chi phí")[1])

    def test_workflow_only_skills_are_refused_with_an_alternative(self):
        code, out = self.ba("adhoc", "ba-refine")
        self.assertEqual(code, 1)
        self.assertIn("ba-review ad-hoc", out)

    def test_turned_off_by_config(self):
        self.config(allow_adhoc=False)
        code, out = self.ba("adhoc", "ba-stories")
        self.assertEqual(code, 1)
        self.assertIn("turned off", out)
        self.assertIn("turned off", self.ba("adhoc")[1])

    def test_folder_inside_requirements_is_refused(self):
        self.config(adhoc_dir="requirements/drafts")
        self.assertEqual(self.ba("adhoc", "ba-spec")[0], 1)

    def test_usage_setting_is_read(self):
        self.config(usage="pipeline")
        self.assertIn("usage default: pipeline", self.ba("adhoc")[1])
        self.config(usage="whatever")
        self.assertIn("usage default: ask", self.ba("adhoc")[1])

    def test_every_stage_is_ad_hoc_or_workflow_only(self):
        names = {n for n, _ in adapters.stages()}
        self.assertEqual(set(ba.ADHOC_STAGES) | set(ba.PIPELINE_ONLY) | set(ba.ANY_MODE), names)
        self.assertFalse(set(ba.ADHOC_STAGES) & set(ba.PIPELINE_ONLY))
        self.assertFalse((set(ba.ADHOC_STAGES) | set(ba.PIPELINE_ONLY)) & set(ba.ANY_MODE))


class CheckFile(AdhocCase):
    def test_good_draft_passes(self):
        code, out = self.ba("check", "--file", self.draft(GOOD))
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  adhoc", out)
        self.assertIn("PASS  gherkin", out)
        self.assertIn("PASS  ambiguity", out, "the BA's words in Inputs and the questions are not flagged")

    def test_missing_banner_warns(self):
        code, out = self.ba("check", "--file", self.draft(GOOD.replace("Ad-hoc draft", "Draft")))
        self.assertEqual(code, 0)
        self.assertIn("WARN  adhoc", out)

    def test_undefined_id_and_thin_story_fail(self):
        text = GOOD.replace("(SRC-01).", "(SRC-01, D-07).")
        text = text[:text.index("# AC-001.3")] + "```\n" + text[text.index("## Open questions"):]
        code, out = self.ba("check", "--file", self.draft(text))
        self.assertEqual(code, 1)
        self.assertIn("FAIL  ids", out)
        self.assertIn("D-07", out)
        self.assertIn("FAIL  gherkin", out)

    def test_ambiguity_in_the_output_warns(self):
        text = GOOD.replace("so that the employee is paid (SRC-01).", "so that the employee is paid.\n\nIt must be fast.")
        self.assertIn("WARN  ambiguity", self.ba("check", "--file", self.draft(text))[1])

    def test_the_template_itself_has_no_fail(self):
        rel = self.draft((PACKAGE / "core" / "templates" / "adhoc.md").read_text(encoding="utf-8"))
        code, out = self.ba("check", "--file", rel)
        self.assertEqual(code, 0, out)

    def test_missing_file_and_missing_feature(self):
        self.assertEqual(self.ba("check", "--file", "adhoc/none.md")[0], 1)
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            ba.main(["--root", str(self.tmp), "check"])

    def test_file_inside_a_feature_warns(self):
        rel = self.draft(GOOD, "requirements/claims/05-stories.md")
        self.assertIn("inside a feature folder", self.ba("check", "--file", rel)[1])


class Documents(unittest.TestCase):
    def test_every_stage_file_says_what_ad_hoc_does(self):
        for name, _ in adapters.stages():
            text = (PACKAGE / "core" / "stages" / f"{name}.md").read_text(encoding="utf-8")
            self.assertIn("**Ad-hoc", text, name)
            description = re.search(r"^description: (.*)$", text, re.M).group(1)
            self.assertEqual("ad-hoc" in description, name in ba.ADHOC_STAGES, name)
            self.assertLessEqual(len(description), 1024, name)

    def test_reference_lists_the_same_skills(self):
        text = (PACKAGE / "core" / "reference" / "adhoc.md").read_text(encoding="utf-8")
        adhoc = text[text.index("## Skills that run ad-hoc"):text.index("## Workflow only")]
        only = text[text.index("## Workflow only"):text.index("## The draft")]
        self.assertEqual(set(re.findall(r"^\| `(ba-[a-z]+)`", adhoc, re.M)), set(ba.ADHOC_STAGES))
        self.assertEqual(set(re.findall(r"^\| `(ba-[a-z]+)`", only, re.M)), set(ba.PIPELINE_ONLY))

    def test_manual_and_routing(self):
        manual = (PACKAGE / "core" / "MANUAL.md").read_text(encoding="utf-8")
        self.assertIn("## 1a. Two ways to work: pipeline and ad-hoc", manual)
        self.assertIn("Pipeline or ad-hoc first", (PACKAGE / "core" / "reference" / "routing.md").read_text(encoding="utf-8"))


class InstallAndAdapters(InstallCase):
    def test_init_writes_visible_defaults_and_update_keeps_choices(self):
        self.assertEqual(self.inst("init", "--tools", "agents-md")[0], 0)
        path = self.tmp / ".ba" / "config.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual((config["usage"], config["allow_adhoc"]), ("ask", True))
        config.update({"usage": "pipeline", "allow_adhoc": False, "ba_version": "0.9.0"})
        path.write_text(json.dumps(config), encoding="utf-8")
        self.assertEqual(self.inst("update")[0], 0)
        config = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual((config["usage"], config["allow_adhoc"]), ("pipeline", False))

    def test_instruction_files_explain_the_two_ways(self):
        self.assertEqual(self.inst("init", "--tools", "agents-md,kiro")[0], 0)
        for rel in ("AGENTS.md", ".kiro/steering/ba-pipeline.md"):
            self.assertIn("Pipeline or ad-hoc", (self.tmp / rel).read_text(encoding="utf-8"), rel)


if __name__ == "__main__":
    unittest.main()
