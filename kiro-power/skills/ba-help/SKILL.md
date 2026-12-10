---
name: ba-help
description: "Command guide: which ba-* skill or ba command fits what the BA wants to do, with inputs and an example; works with no feature. Use for: help, which command, how do I…, what can this do; trợ giúp, dùng lệnh nào, muốn làm X thì làm sao, tool này làm được gì."
metadata:
  version: "1.4.0"
  package: ba-pipeline
---

# ba-help

## Running BA Pipeline from this power

This power carries the whole workflow in its `package/` folder; the project keeps only its data (`requirements/`,
`audit/`, `.ba/config.json`, `.ba/local/` overrides). Once per session, find the copy to use:

1. **The project pinned its own copy?** If `.ba/tools/ba.py` exists in the project, use it: `python .ba/tools/ba.py`
   and the files in `.ba/core/`.
2. **Otherwise use the power's package** — the folder that holds `ba-pipeline.package`, i.e. `package/` next to this power's
   `skills/` folder. If `.ba/config.json` has `"package"`, that is the path. If you don't know this skill's folder,
   find the marker:
   - Windows (PowerShell): `Get-ChildItem -Path "$env:USERPROFILE\.kiro" -Recurse -Filter ba-pipeline.package -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty DirectoryName`
   - macOS / Linux: `find ~/.kiro -name ba-pipeline.package 2>/dev/null | head -1 | xargs dirname`
   - Not found (the power was imported from a folder elsewhere): ask the BA where the `kiro-power` folder is.
3. Run `python "<package>/tools/ba.py" where --save` from the project root (use `python3` on macOS/Linux; Python
   3.9+ is needed — if it is missing, ask the BA to install it). It prints the command, the manual and the core
   folder to use from now on, and saves the package path in `.ba/config.json` for the next sessions.

In the text below, `ba <command>` means that command (`python "<package>/tools/ba.py" <command>`), `.ba/core/` means
the core folder `ba where` printed, and `templates/…`, `checklists/…`, `profiles/…`, `reference/…` resolve to
`.ba/local/<path>` if the project has it, otherwise `<core>/<path>`. Run commands from the project root.

In Kiro: use a normal chat (Vibe) session, not Spec mode. Human gates are closed by the approver — never by you; in
controlled mode the approver runs `ba approve` in an operating-system terminal outside Kiro.

Read the operating manual (`<core>/MANUAL.md`, or the **ba-pipeline** skill) once per session before the first
stage, then follow this playbook exactly.

---

# /ba-help — Which command for what I want to do

> **Ad-hoc:** this skill works the same in the pipeline and ad-hoc: it only reads the routing table and writes no
> file. It needs no feature and runs no `ba turn`.

The BA asks how to do something ("tôi muốn viết URD thì dùng lệnh nào?", "how do I record the PO's answers?") or
what the tool can do. Answer from the workflow's own files, never from memory.

1. **Look it up.** Run `ba help "<the BA's words>"`. It matches the request against `reference/routing.md`
   (English and Vietnamese examples) and prints the best skills or commands, what each does, whether it runs
   ad-hoc, and the minimum input. With no words (`ba help`), it prints the whole guide grouped by phase.
2. **Answer in the BA's language**, in this shape (max ~10 lines):

   ```
   👉 <skill or command> — <what it does, one line>
   Cần có / You need: <minimum input; for the pipeline, the stage that should come before>
   Ví dụ / Example: "<a sentence the BA can type>" (or /<skill>)
   Ad-hoc: <yes: works without a feature | no: needs a feature — start with /ba-start>
   Cũng có thể / Also: <a second match, if any>
   ```

3. **Ambiguous request** (the output lists two skills, or a row from *Ambiguous on purpose*): show both with one
   line each on when to pick which, and ask which one the BA means. Never start the stage from here.
4. **Nothing matches:** say so, print the short guide (`ba help`), and suggest the closest one or two. If the BA
   wants something BA Pipeline doesn't do, say so plainly rather than stretching a stage to fit.
5. **Where am I in a feature?** If the BA asks what to do next *in a feature*, that is `/ba-next`, not help: say so
   and offer to run it.

Do not run the matched stage unless the BA asks you to; this skill only tells the BA how.

## Finish with
- **Done:** the command(s) that fit, with an example.
- **Needs your decision:** which one, when two fit.
- **Next step:** "Gõ câu ví dụ ở trên, hoặc nói *chạy luôn* để tôi bắt đầu." / "Type the example, or say *go* and I'll
  start."
