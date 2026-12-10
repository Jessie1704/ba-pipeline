---
name: ba-help
description: Command guide: which ba-* skill or ba command fits what the BA wants to do, with inputs and an example; works with no feature. Use for: help, which command, how do I…, what can this do; trợ giúp, dùng lệnh nào, muốn làm X thì làm sao, tool này làm được gì.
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
