---
name: ba-docs
description: "Produce formal documents from a feature's artifacts for readers outside the delivery team — a BRD for sponsors, a URD (use case by use case, for users), a User Story document (business workflow, stories with acceptance criteria) and a user guide (only behaviour that passed UAT) — in requirements/<slug>/docs/, with evidence labels, source traceability, PlantUML diagrams (use case, activity, sequence) drawn into the Word copy, and their own approval; URD and User Story in Vietnamese, English or Japanese. Use when the organisation requires a BRD, URD or user story document, when the BA asks for a user guide, or before go-live. Tiếng Việt: tạo BRD, URD, tài liệu User story, hướng dẫn sử dụng — có sơ đồ, truy vết nguồn, phê duyệt; chọn tiếng Việt, Anh hoặc Nhật. Also runs ad-hoc, without a feature, on text or files the BA gives (draft in adhoc/). Dùng lẻ (ad-hoc) được, không cần feature."
metadata:
  version: "1.2.1"
  package: ba-pipeline
---

# ba-docs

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

# /ba-docs <brd | urd | user-story | user-guide> [--lang vi|en|ja] — Formal documents, generated from the truth

> **Start:** `ba context <slug> ba-docs`. Each turn ends with `ba turn <slug> --events …`.
> Documents have no numbered gate: each one is approved on its own (step 7), and `ba check --only docs` guards it.
>
> **Ad-hoc** (MANUAL §1a — no feature named, or the BA says ad-hoc): skip `ba context`, the stage card, gates and
> `ba turn`; never write in a feature. Get the file from `ba adhoc ba-docs --topic "…"`, frame it with
> `templates/adhoc.md`, end with `ba check --file <path>`. **Input:** the document type (BRD, URD, User Story, user guide) and
> its sources — ask if it is missing — and, for URD and User Story, the language. **Keep:** the template's structure, every gap named, status *Draft*. **Leave
> out:** approval and the feature's document check. Details: `reference/adhoc.md`.

Documents are **views of the artifacts, not new requirements**. Every statement comes from `01`–`12`, `rtm.md` or a
source, with its ID; a gap is a `Q-` in `02-questions.md`, never filler text. Write in the feature's *Language*;
keep IDs and canonical values in English. If the BA didn't name a document, ask which one and for whom: a **URD**
describes the system use case by use case for user representatives; a **User Story document** describes the business
workflow and each story with its acceptance criteria for the delivery team and the customer's reviewers.

## When each document can be written

| Document | Reader | Earliest | Final when | Approver (from *Governance*) |
|----------|--------|----------|------------|------------------------------|
| `docs/brd.md` | sponsor, business owner, steering committee | Scope gate (3) passed | Spec (7) done; re-issued on every approved CR | Business owner / sponsor; PO confirms |
| `docs/urd.md` | user representatives, UX, UAT | Stories (5) done (and UX 6 if there is a UI) | Spec (7) done | A user representative reviews; PO approves |
| `docs/user-story.md` | delivery team, customer reviewers, QA | Stories (5) done | Spec (7) done; re-issued on every approved CR | PO approves |
| `docs/user-guide[-<role>].md` | end users, support, trainers | Handoff (9), as a draft | After the acceptance decision (11): only behaviour whose RTM rows are `Covered` | PO or business owner; support lead reviews |

Stop and say why (keep the document *Draft*) when: the earliest point isn't reached; the business owner or PO isn't
named in *Governance*; two sources contradict each other with no decision; an approver is asked to approve a
document that still has open *Unknown* items.

## Steps

1. **Pick the template** — `templates/docs/brd.md`, `urd.md`, `user-story.md` or `user-guide.md` (a project
   override in `.ba/local/templates/docs/` wins: many organisations have a house format; keep their headings and map
   the content). **Language** (URD and User Story): `--lang vi|en|ja`, or the feature's *Language* when the BA doesn't
   say; the template is `<doc>.vi.md`, `<doc>.md` (English) or `<doc>.ja.md`. Copy it to
   `requirements/<slug>/docs/<doc>.md` — the file name has no language: one URD per feature. Headings and the content
   are in the chosen language; the first column of *Document information* stays as it is (*Document*, *Version*,
   *Review status* are read by the checks).

2. **Fill it from the artifacts, by reference.** The template says which artifact feeds each section (goals from
   `03-scope.md`, rules from `07-spec.md`, roles from `04-model.md`, use cases from flows and stories, messages from
   the `MSG-` catalogue, screens from `06-ux.md`…). Quote IDs; copy exact wording for rules and messages. Label every
   statement that is not a plain copy of an approved artifact: **[Fact]** (cites `SRC-`/`D-`), **[Assumption]**
   (`A-`), **[Inference]** (with its basis) or **[Unknown]** (a `Q-`, with an owner).

3. **Diagrams — PlantUML, drawn from the model.** The templates hold a ```plantuml block wherever a diagram belongs:
   the **use case diagram** (every actor of the roles, every use case, the system boundary; `<<include>>`/`<<extend>>`
   only where the flows say so), an **activity diagram** per use case or story (one swimlane per actor or system,
   every decision with all its outcomes, the `MSG-` shown on error paths), a **sequence diagram** when a use case
   calls another system (`INT-`), and the **state** or **class** diagrams of `04-model.md` where the reader needs
   them. Build each one from `04-model.md` (flows, states, roles, domain model) and `07-spec.md`: same steps, same
   names, same IDs — a diagram is a view, never a new requirement. Every block is a complete `@startuml … @enduml`;
   quote labels with spaces or punctuation (`actor "Khách hàng" as KH`); keep aliases ASCII. Below each activity
   diagram, the step table (step, actor, action, rules/messages) says the same in words. `ba export` draws the blocks
   (step 8); if PlantUML isn't installed the Word copy shows the source.

4. **User guide only — what really works.** Run `ba rtm <slug>`. Describe a task only if all its AC rows are
   `Covered`; tasks still pending go to *Coming soon / known limitations* with the known-issue owner from
   `12-release.md`. Per task: who, when, steps with the screen (`SCR-`) and the exact messages (`MSG-`), what to do
   when it goes wrong, who to ask. No screenshots invented: mark `[screenshot: SCR-04, state Empty]` for the
   team to capture from the tested build.

5. **No new requirements.** Anything the document needs that the artifacts don't say (a KPI target, an SLA, a
   persona, a usability threshold) becomes a `Q-` for its owner and an *Unknown* line — or goes back to the right
   stage (`/ba-scope`, `/ba-spec`) — never a number you made up.

6. **Self-check before review:** every section filled or explicitly "not applicable (why)"; every rule and message
   identical to `07-spec.md`; every *Unknown* is a registered `Q-` with an owner; every
   diagram shows the same actors, steps and IDs as the text; `ba check <slug> --only
   docs,ids,ambiguity` has no FAIL. Set *Review status* to `In review`. Mark it *AI draft — <approver> to review*.

7. **Approval.** Send the document to its approver (table above). Their decision is a `D-` ("BRD v1.0 approved
   by …", with the email or minutes as a `SRC-`); then set *Review status* `Approved`, fill the approval table, and
   log `docs.generated` (summary: document and version) and `approval.recorded` with the approver as `actor`, the
   `D-`/`SRC-` in `refs`, and the document's file name in the summary (`brd.md v1.0 approved`). `ba check
   --only docs` FAILs a document marked Approved without that event.

8. **A Word copy, when someone needs one** ("send the BRD to the sponsor", "xuất Word"): `ba export <slug> --doc
   <brd|urd|user-story|user-guide>` (or `--docs` for all; `--lang vi|en|ja` for the cover's language) writes `exports/<slug>-<doc>-v<version>.docx`. Its cover shows the
   version and the approval **as the log shows it** — *Approved by … on … (D-NN)*, *In review*, *Draft*, or *Changed
   after approval* when the file no longer matches the approved one. The markdown stays the source: edits go there,
   never into the Word copy. pandoc is used if it is installed (`--engine auto`), otherwise the built-in converter;
   the house Word template's styles come from `.ba/local/templates/docs/reference.docx` (or `--reference <file>`).
   Exporting is not an approval and is not logged.
   - **House template.** URD and User Story are written into a Word template: the organisation's own, found in
     `.ba/local/templates/docs/` as `<doc>.<lang>.docx`, `<doc>.docx` or `house.docx` (any document can have one),
     otherwise the neutral `templates/docs/house.docx`. Its cover, logo, headers, footers and table of contents stay;
     the content goes where its `{{BODY}}` paragraph is, and `{{TITLE}}`, `{{VERSION}}`, `{{STATUS}}`… take the
     document's values (`templates/docs/README.md`). `--template <file>` picks another, `--template none` uses none.
   - **Diagrams.** With PlantUML installed (`.ba/local/tools/plantuml.jar` + Java, `BA_PLANTUML`, or a `plantuml`
     command), each block becomes a picture: SVG that Word 365 can turn into editable shapes (right-click → *Convert
     to Shape*) with a PNG fallback for older Word. The sources, SVG and PNG are kept in `exports/diagrams/`. Edits
     made in Word are lost at the next export: change the block in the markdown instead. Without PlantUML the copy
     shows the source and the export says how to install it. Graphviz is optional: when the export says a large
     diagram would lay out better, suggest the BA installs it (https://graphviz.org/download/).

9. **Keep it current.** An approved CR that changes what a document says re-opens it: bump the version, list the
   changes in *Document history*, and repeat steps 6–7. A user guide is re-issued with each release.

## Finish with
- **Done:** document, version, status, open *Unknown* items with owners.
- **Needs your decision:** who approves (if *Governance* doesn't say), and the open questions.
- **Next step:** send it for approval (a Word copy: `ba export <slug> --doc <name>`; say whether the diagrams were
  drawn, and if not, how to install PlantUML); for user guides,
  `/ba-release` hands it over with the release.
