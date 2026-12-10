# Project context — the organisation's standing facts

Facts that are true for **every** feature in this project and that the AI must not guess: who decides what, the
house standards for documents, the business terms, the rules that apply everywhere. `ba context <feature> <stage>`
gives each stage only the pages it needs (the `stages:` line at the top of each page), cut to a few dozen lines, so
the AI works from the same facts in every session instead of from memory.

| Page | What goes in it | Read by |
|------|-----------------|---------|
| `organisation.md` | units, decision rights, approval policy, delivery process | start, intake, scope, review, handoff, docs, change |
| `stakeholders.md` | people, roles, what each one can answer or approve | start, intake, elicit, scope, refine, uat, release, change |
| `glossary.md` | business terms and abbreviations, with the meaning the business uses | every stage |
| `standards.md` | document standards (house Word templates, language, numbering), regulations, NFR baselines | stories, spec, review, handoff, docs |

**How it differs from the other folders.** `knowledge/<system>/` (from `/ba-discover`) describes *one existing
system as it works today*. `context/` holds what is true *across systems and features*. `.ba/local/` overrides the
workflow's own templates and checklists; it is not about the business.

**Rules**
- People write and own these pages; the AI edits one only when the BA asks, and never sets `status: Verified`.
- Every line comes from a source (a policy, an org chart, a signed standard): give it in the *Source* column or at
  the end of the line. No source → leave it out, or write it as an open question at the bottom of the page.
- `status: Draft` pages are used as **assumptions** (`A-`), `Verified` pages as facts. The owner verifies a page
  after reading it and fills `owner:` and `updated:`.
- A feature that relies on a page cites it once as a source (`SRC-NN | context/standards.md | updated <date>`).
  A feature source that contradicts a page becomes a question (`Q-`) for the page's owner — never pick one silently.
- Keep each page short (under ~60 lines; `.ba/config.json` → `context_max_lines`). Long material (a full policy, a
  Word template) stays in its own file; the page names it and says where it is.
- No personal data beyond names and roles; no secrets.

`ba project-context` lists the pages and their status; `ba project-context --stage ba-docs` prints what one stage
gets (useful in ad-hoc work).
