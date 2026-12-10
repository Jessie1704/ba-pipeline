# Pilot: source-extractor and consistency-checker

Two read-only sub-agents (MANUAL §7a), **off by default**. This page says how to measure them before they become the
default, so the decision rests on numbers from your own projects, not on the idea of "more agents".

Turn the pilot on per project: `.ba/config.json` → `"pilot_agents": true`. `ba context` then lists the helper for the
stages that use it; with the pilot off nothing changes. Works where the tool has sub-agents (Claude Code:
`.claude/agents/`, GitHub Copilot: `.github/agents/`); elsewhere the stages skip the helpers.

## 1. consistency-checker — does it catch what the reviewer misses?

1. `python tests/evals/seed_inconsistencies.py --out <dir>` — a copy of the example with 8 known inconsistencies
   (values, a state name, a role name, a stale decision, a wrong link). `ba check` finds none of them: they are
   meaning, not form. Keep `answer-key.json` out of the AI's reach (move it elsewhere).
2. Install BA Pipeline in `<dir>` (`python install.py init --target <dir> --tools claude`). New session.
3. **Run A — pilot off:** `/ba-review expense-claims`. Save `08-review.md` as `review-A.md`; note the tokens
   (`/cost` in Claude Code) and minutes.
4. **Run B — pilot on:** restore the seeded copy, set `pilot_agents: true`, new session, same command. Save as
   `review-B.md`, note tokens and minutes.
5. Score each run against the key: a seed is **found** when a finding names both places (or the wrong value and the
   right one). Count findings that are not seeds and are wrong (**false alarms**).

## 2. source-extractor — less context, same facts?

1. Pick a feature with **long** sources (> 15 pages or > 3 files; the example's sources are too small — use a real,
   masked project). Copy it twice without `01-intake.md`.
2. **Run A — off:** `/ba-intake <slug>`. **Run B — on:** same, with the pilot on. Fresh session each time.
3. Measure: main-conversation context after the stage (`/context` in Claude Code), total tokens (`/cost`), number of
   facts in `01-intake.md`, contradictions found, and — on 20 facts picked at random from run B — how many quotes are
   really in the source at the stated location.

## 3. Record and decide

| Date | Tool / model | Helper | Run | Found / 8 (checker) or facts · contradictions (extractor) | False alarms or bad quotes | Main context | Total tokens | Minutes |
|------|--------------|--------|-----|-------------------------------------------------------------|----------------------------|--------------|--------------|---------|
|      |              |        | A   |                                                             |                            |              |              |         |
|      |              |        | B   |                                                             |                            |              |              |         |

**Make a helper the default** (pilot on in the project templates) only if, over at least 3 runs each:
- consistency-checker: run B finds at least 2 more seeds than run A on average, with no more false alarms, for under
  1.5× the tokens;
- source-extractor: main context at least 40% smaller, no fewer contradictions found, and ≥ 19 of 20 quotes check out.

Otherwise leave it off and record why in CHANGELOG — a helper that doesn't earn its tokens is not kept.

Tiếng Việt: bật thử bằng `"pilot_agents": true`, chạy mỗi stage hai lần (tắt/bật) trên cùng dữ liệu, ghi số liệu vào
bảng trên. Chỉ bật mặc định khi đạt ngưỡng ở trên.
