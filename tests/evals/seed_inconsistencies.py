#!/usr/bin/env python3
"""Make a copy of the expense-claims example with known inconsistencies, for the consistency-checker pilot.

  python tests/evals/seed_inconsistencies.py --out <empty folder>

Writes <out>/requirements/expense-claims/ (the example with the seeds applied) and <out>/answer-key.json (what was
changed, where, and the value it contradicts). Run /ba-review on the copy with the pilot off and on, then score the
findings against the key (tests/evals/subagents-pilot.md). The example in examples/ is never changed.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[2]
FEATURE = "expense-claims"
# (id, kind, file, old text, new text, what it now contradicts)
SEEDS = [
    ("S1", "value", "03-scope.md", "Approve claims with a claimed total > €1,000;", "Approve claims with a claimed total > €2,000;",
     "BR-007 in 07-spec.md: department head above €1,000.00"),
    ("S2", "value", "06-ux.md", "JPEG/PNG/PDF ≤ 10 MB, ≤ 5", "JPEG/PNG/PDF ≤ 20 MB, ≤ 5",
     "BR-012 and MSG-07 in 07-spec.md: max 10 MB"),
    ("S3", "value", "07-spec.md", "require a reason of 5–500 characters", "require a reason of 10–500 characters",
     "06-ux.md Reason field and 04-model.md: 5–500 chars"),
    ("S4", "value", "05-stories.md", "exported to the ERP every day at 18:00", "exported to the ERP every day at 17:00",
     "BR-011 and INT-01 in 07-spec.md: 18:00"),
    ("S5", "state", "04-model.md", "AwaitingApprover --> InApproval", "WaitingForApprover --> InApproval",
     "the state AwaitingApprover in the transition table and BR-018"),
    ("S6", "decision not applied", "03-scope.md", "Finance Controller (> €500)", "Finance Controller (> €750)",
     "BR-007 and D-032: Finance Controller above €500.00"),
    ("S7", "link", "06-ux.md", "| 5–500 chars | Always | BR-013 |", "| 5–500 chars | Always | BR-012 |",
     "BR-012 is about receipt files, not the reason length (BR-013)"),
    ("S8", "name", "05-stories.md", "Finance Controller", "Finance Manager",
     "no role 'Finance Manager' anywhere else; scope and model name the Finance Controller"),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--out", required=True, help="an empty or new folder")
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        print(f"error: {out} is not empty", file=sys.stderr)
        return 1
    target = out / "requirements" / FEATURE
    shutil.copytree(PACKAGE / "examples" / "requirements" / FEATURE, target)
    key = []
    for ident, kind, name, old, new, contradicts in SEEDS:
        path = target / name
        text = path.read_text(encoding="utf-8")
        if old not in text:
            print(f"error: seed {ident}: text not found in {name} - the example changed; update SEEDS", file=sys.stderr)
            return 1
        line = text[: text.index(old)].count("\n") + 1
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        key.append({"id": ident, "kind": kind, "file": name, "line": line, "now": new, "was": old,
                    "contradicts": contradicts})
    (out / "answer-key.json").write_text(json.dumps({"feature": FEATURE, "seeds": key}, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8")
    print(f"{len(key)} seeds in {target}; key in {out / 'answer-key.json'} (keep it away from the AI)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
