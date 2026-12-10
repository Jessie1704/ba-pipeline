"""Tests for the project context (context/, `ba project-context`) and what `ba context` takes from it."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ba import FEATURE, PACKAGE, ProjectCase, ba  # noqa: E402

GLOSSARY_ROW = "| Tạm ứng | Khoản tiền công ty ứng trước cho chuyến công tác | Hoàn ứng | Quy chế QC-05 §2 |"


class ProjectContext(ProjectCase):
    def init(self):
        code, out = self.ba("project-context", "--init")
        self.assertEqual(code, 0, out)
        return self.tmp / "context"

    def fill(self, page, old, new, status=None):
        path = self.tmp / "context" / page
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        text = text.replace(old, new, 1)
        if status:
            text = text.replace("status: Draft", f"status: {status}", 1)
        path.write_text(text, encoding="utf-8")

    def test_init_creates_pages_once_and_logs_it(self):
        folder = self.init()
        self.assertTrue({"README.md", "glossary.md", "organisation.md", "stakeholders.md", "standards.md"}
                        <= {p.name for p in folder.glob("*.md")})
        log = [json.loads(l) for l in (self.tmp / "audit" / "workspace.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertIn("context.updated", [e["type"] for e in log])
        self.assertIn("context/glossary.md", [e.get("file") for e in log])
        self.fill("glossary.md", "|------|", "|------|\n" + GLOSSARY_ROW)
        self.assertIn("already exists", self.ba("project-context", "--init")[1])
        self.assertIn("Tạm ứng", (folder / "glossary.md").read_text(encoding="utf-8"), "init never overwrites a page")

    def test_empty_templates_add_nothing_to_context(self):
        self.init()
        out = self.ba("context", FEATURE, "ba-spec")[1]
        self.assertNotIn("## Project context", out)

    def test_filled_page_reaches_the_stages_it_names_only(self):
        self.init()
        self.fill("standards.md", "| Response time | | |", "| Response time | 2 s for 95% of requests | IT policy CS-7 |")
        self.assertIn("2 s for 95%", self.ba("context", FEATURE, "ba-spec")[1])
        self.assertNotIn("2 s for 95%", self.ba("context", FEATURE, "ba-elicit")[1])
        self.assertNotIn("| Availability |", self.ba("context", FEATURE, "ba-spec")[1], "unfilled rows are left out")

    def test_draft_is_an_assumption_verified_is_a_source(self):
        self.init()
        self.fill("glossary.md", "|------|", "|------|\n" + GLOSSARY_ROW)
        out = self.ba("context", FEATURE, "ba-stories")[1]
        self.assertIn("Tạm ứng", out)
        self.assertIn("use it as an assumption", out)
        self.fill("glossary.md", "owner:", "owner: Lan (Finance)", status="Verified")
        out = self.ba("context", FEATURE, "ba-stories")[1]
        self.assertIn("context/glossary.md (Verified, owner Lan (Finance))", out)
        self.assertNotIn("use it as an assumption", out)

    def test_long_page_is_cut(self):
        self.init()
        rows = "\n".join(f"| Term {n} | meaning {n} | | doc |" for n in range(100))
        self.fill("glossary.md", "|------|", "|------|\n" + rows)
        out = self.ba("project-context", "--stage", "ba-spec")[1]
        self.assertIn("more lines - open context/glossary.md", out)
        self.assertNotIn("Term 99 ", out)

    def test_status_lists_pages(self):
        self.assertIn("--init", self.ba("project-context")[1])
        self.init()
        out = self.ba("project-context")[1]
        self.assertIn("glossary.md", out)
        self.assertIn("stages: all", out)


class PilotAgents(ProjectCase):
    def test_listed_only_when_the_pilot_is_on(self):
        self.assertNotIn("Pilot sub-agents", self.ba("context", FEATURE, "ba-review")[1])
        config = self.tmp / ".ba" / "config.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(json.dumps({"requirements_dir": "requirements", "pilot_agents": True}), encoding="utf-8")
        self.assertIn("consistency-checker", self.ba("context", FEATURE, "ba-review")[1])
        self.assertIn("source-extractor", self.ba("context", FEATURE, "ba-intake")[1])
        self.assertNotIn("Pilot sub-agents", self.ba("context", FEATURE, "ba-stories")[1])

    def test_every_pilot_has_an_agent_file(self):
        names = {n for pilots in ba.PILOT_AGENTS.values() for n, _ in pilots}
        for name in names:
            self.assertTrue((PACKAGE / "core" / "agents" / f"{name}.md").is_file(), name)


class PilotSeeds(unittest.TestCase):
    def test_seed_script_still_applies_to_the_example(self):
        import subprocess
        import tempfile
        import shutil
        base = Path(tempfile.mkdtemp(prefix="ba-seed-"))
        self.addCleanup(shutil.rmtree, base, True)
        out = base / "copy"
        result = subprocess.run([sys.executable, str(PACKAGE / "tests" / "evals" / "seed_inconsistencies.py"), "--out",
                                 str(out)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        key = json.loads((out / "answer-key.json").read_text(encoding="utf-8"))
        self.assertEqual(len(key["seeds"]), 8)


if __name__ == "__main__":
    unittest.main()
