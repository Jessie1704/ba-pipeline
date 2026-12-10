"""Tests for `ba help` and the skill descriptions the AI tools route on. Run:  python -m unittest discover -s tests -v"""

import io
import json
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "tools"))
import adapters  # noqa: E402
import ba  # noqa: E402

CASES = json.loads((PACKAGE / "tests" / "evals" / "routing-cases.json").read_text(encoding="utf-8"))["cases"]
# Claude Code shares one budget among all skill descriptions (about 1% of the context window) and cuts the rest:
# short descriptions keep every trigger phrase, the Vietnamese ones included, in what the model sees.
DESCRIPTION_MAX, DESCRIPTIONS_TOTAL_MAX = 400, 7000


def run(*argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = ba.main(["--root", str(PACKAGE), "help", *argv])
    return code, out.getvalue()


class Help(unittest.TestCase):
    def test_every_case_ranks_the_expected_skill_first(self):
        misses = []
        for case in CASES:
            _, out = run(case["say"])
            first = next((l for l in out.splitlines() if l.startswith("1. ")), "")
            ok = "Ambiguous" in first if case["expect"] == "ambiguous" else re.match(rf"^1\. /{case['expect']}\b", first)
            if not ok:
                misses.append(f"{case['say']!r} -> {first or 'no match'} (expected {case['expect']})")
        self.assertEqual(misses, [])

    def test_guide_without_words_lists_every_skill(self):
        code, out = run()
        self.assertEqual(code, 0)
        for name, _ in adapters.stages():
            self.assertIn(f"/{name}", out)

    def test_no_match_says_so(self):
        code, out = run("qwerty zxcv")
        self.assertEqual(code, 1)
        self.assertIn("No match", out)

    def test_typed_without_accents_still_matches(self):
        self.assertIn("1. /ba-docs", run("tai lieu huong dan su dung")[1])

    def test_answer_says_whether_it_runs_ad_hoc(self):
        out = run("tôi muốn viết URD")[1]
        self.assertIn("ad-hoc: yes", out)
        self.assertIn("minimum input", out)
        self.assertIn("ad-hoc: no", run("làm gì tiếp?")[1])


class Descriptions(unittest.TestCase):
    def test_short_enough_to_survive_the_skill_listing_budget(self):
        descriptions = dict(adapters.stages())
        for name, text in descriptions.items():
            self.assertLessEqual(len(text), DESCRIPTION_MAX, name)
            self.assertIn("Use ", text, f"{name}: say when to use it")
            self.assertTrue(re.search(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", text),
                            f"{name}: give Vietnamese trigger words too")
        self.assertLessEqual(sum(map(len, descriptions.values())), DESCRIPTIONS_TOTAL_MAX)

    def test_every_skill_has_a_routing_row(self):
        routing = (PACKAGE / "core" / "reference" / "routing.md").read_text(encoding="utf-8")
        for name, _ in adapters.stages():
            if name != "ba-step":  # run from the stage plan, never from a phrase
                self.assertIn(f"`{name}`", routing, name)


if __name__ == "__main__":
    unittest.main()
