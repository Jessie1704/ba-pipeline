# Trigger check — does the AI pick the right skill without a /command?

`routing-cases.json` holds requests a BA types in plain words (Vietnamese and English) and the skill that should
handle each one. Two checks use it:

1. **Automatic** (`tests/test_help.py`, runs with the other tests): `ba help "<words>"` must rank the expected skill
   first. This checks the routing table the AI reads (`core/reference/routing.md`).
2. **Manual, in the AI tool** — run it after changing a skill description, the routing table, or the tool's
   version, because what the model sees depends on the tool:
   1. Install BA Pipeline in an empty test project (`python install.py init --target <dir> --tools claude`), or import the
      Kiro Power. Start a **new** session (skills load at start).
   2. For each case, open a fresh chat and type `say` exactly. Do not type a /command.
   3. Record which skill the AI loads first (Claude Code shows "Skill(ba-…)"; Kiro shows the skill or steering file
      it reads). For `ambiguous`, a pass is one clarifying question and no file written.
   4. Fill in the table below. Target: at least 28 of 32 correct, every miss explained.

| Date | Tool and version | Model | Correct / 32 | Misses (case → skill picked) |
|------|------------------|-------|--------------|-------------------------------|
|      |                  |       |              |                               |

Kiểm tra tay sau mỗi lần sửa mô tả skill hoặc bảng routing: mở chat mới, gõ đúng câu `say`, ghi lại skill AI chọn.
Đạt khi đúng từ 28/32 câu trở lên.
