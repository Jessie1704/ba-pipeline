# Changelog

All notable changes to BA Pipeline and to its predecessors, BA Guardian Angel (1.x) and BA Copilot (0.x). Versions
follow semantic versioning: a **major** bump changes artifact formats or the audit log in a way existing features
must migrate; **minor** adds stages, checks or profiles; **patch** fixes wording and bugs.

## 1.4.0 — 2026-12-10 — Help, shorter skill descriptions, project context, pilot sub-agents

### Added
- **`/ba-help` and `ba help "<words>"`** — which skill or command fits what the BA wants to do, in English or
  Vietnamese (with or without accents): what it does, whether it runs ad-hoc, the minimum input. It reads
  `reference/routing.md`, so the answer and the AI's own routing come from the same table. `ba help` alone prints
  the whole guide by phase. Works with no feature and writes nothing.
- **Project context, `context/`** (`ba project-context --init`): decision rights, stakeholders, business glossary,
  document standards, regulations and NFR baselines that hold for every feature. Each page names the stages that need
  it; `ba context` gives a stage only those pages, filled-in part only, cut to `context_max_lines` (60). *Draft* pages
  are assumptions, *Verified* pages sources; a contradiction with a feature source becomes a question. Changes are
  recorded in the workspace audit log (`context.updated`, file hashes). `ba project-context --stage <stage>` serves
  ad-hoc work. `/ba-start` offers to set it up once.
- **Pilot sub-agents, off by default** (`.ba/config.json` → `pilot_agents: true`, MANUAL §7a):
  `source-extractor` reads long or many sources for `/ba-intake` and `/ba-discover` in its own context and returns
  facts with verbatim quotes and locations; `consistency-checker` finds the same fact stated differently across a
  feature's files for `/ba-review`, `/ba-handoff` and `/ba-change`. Generated for Claude Code (`.claude/agents/`) and
  GitHub Copilot (`.github/agents/`). `tests/evals/subagents-pilot.md` and `tests/evals/seed_inconsistencies.py`
  (8 known inconsistencies `ba check` can't see) measure them before they become the default.
- **Trigger check:** `tests/evals/routing-cases.json` — 32 plain-language requests (Vietnamese and English) with the
  skill that should take them; `ba help` must rank it first (automatic test), and `tests/evals/README.md` gives the
  manual check in Claude Code or Kiro.

### Changed
- **Skill descriptions cut to ≤ 400 characters each (5,400 in all, was 12,150)**, with the Vietnamese trigger words
  next to the English ones instead of at the end. Claude Code shares one budget among all skill descriptions and cuts
  what doesn't fit — the Vietnamese tail went first. The full detail stays in the stage files.

## 1.3.0 — 2026-12-09 — Diagrams, User Story document, house Word templates, three languages

### Added
- **PlantUML diagrams in documents.** A ```plantuml block is drawn by `ba export` into the Word copy as SVG (Word 365:
  right-click → *Convert to Shape* to edit it) with a PNG fallback; the source, SVG and PNG of each diagram are kept
  in `exports/diagrams/`. PlantUML is found through `BA_PLANTUML`, `.ba/local/tools/plantuml.jar` (+ Java) or a
  `plantuml` command; Graphviz is optional (Smetana layout without it, a hint for large diagrams). Without PlantUML
  the copy shows the source and the export says how to install it. A block PlantUML rejects is shown as source with
  the line of the error. pandoc gets the PNG; `--engine auto` prefers the built-in converter to keep the SVG.
- **User Story document** (`/ba-docs user-story`, `docs/user-story.md`): versioning and RASCI, purpose and scope,
  glossary, product overview and actors, business workflow (swimlane diagram, roles, RACI, step table), use case
  diagram, system overview, conventions, then every story: statement (who / what / why), actor and data conditions,
  business rules, workflow diagram, acceptance criteria. Approved by the PO.
- **URD rewritten use case by use case:** introduction (overview, current situation, requirements, terms, references),
  system overview (use case diagram, function list), per use case a specification table, an activity diagram with
  swimlanes and its step table, a sequence diagram when another system is called, other requirements (an SLA / NFR
  checklist with who must answer), requirement summary and priority.
- **Three languages** for URD and User Story: `urd.md` / `urd.vi.md` / `urd.ja.md`, `user-story.md` /
  `user-story.vi.md` / `user-story.ja.md`, same sections. `/ba-docs … --lang vi|en|ja`; `ba export --lang` sets the
  cover's language (Japanese cover labels added); the feature's *Language* is read as English, Vietnamese or Japanese
  (also *Tiếng Việt*, *日本語*, *Tiếng Nhật*).
- **House Word templates.** `ba export` writes URD and User Story into a .docx template — `--template`, else
  `.ba/local/templates/docs/<doc>.<lang>.docx`, `<doc>.docx`, `house.docx`, else the neutral
  `templates/docs/house.docx` — keeping its cover, logo, headers, footers and table of contents (refreshed when Word
  opens it). The body goes where `{{BODY}}` is; `{{TITLE}}`, `{{DOCUMENT}}`, `{{VERSION}}`, `{{STATUS}}`, `{{DATE}}`,
  `{{FEATURE}}`, `{{SOURCE}}`, `{{CONTENTS}}`, `{{PAGE}}` take the document's values, also when Word split them over
  several runs. Headings start at Heading 1; where the template numbers its headings itself, the markdown's numbers
  are left out. `--template none` keeps BA Pipeline's own cover. `templates/docs/README.md` explains how to turn an
  organisation's template into one; `tools/house_template.py` rebuilds the neutral one.

### Changed
- **Diagrams are PlantUML everywhere:** `04-model.md` (activity with swimlanes, state, class diagram), `06-ux.md`
  (journey and navigation map), `/ba-model`, `/ba-ux`, the profiles and the handoff brief. Mermaid blocks in existing
  features still export (as source).
- 17 new tests (256 in total).

## 1.2.1 — 2026-12-03 — Kiro updates work

### Fixed
- **Kiro: *Check for updates* failed** with *"No name was provided for author"*. Kiro updates a power by pulling its
  own clone (`~/.kiro/powers/repos/<name>/`), and that pull needs a git author the clone doesn't have; every update
  re-clones without one. When BA Pipeline runs from `~/.kiro/powers/installed/<name>/package`, `ba where`,
  `ba context` and `ba adhoc` now give that clone a neutral author (*Kiro power updater*) in its own `.git/config` —
  written directly, no git needed; nothing else is touched. READMEs and both user guides explain it, with the manual
  command for an update right after a fresh install. 5 new tests (239 in total).

## 1.2.0 — 2026-12-03 — Word copies of documents

### Added
- **`ba export` writes Word documents.** `ba export <feature> --doc brd|urd|user-guide` (or `docs/<name>.md`),
  `--docs` for every document of the feature, `--file <path>` for any markdown file such as an ad-hoc draft (no feature
  needed). Output: `exports/<feature>-<doc>-v<version>.docx`. `ba export <feature>` alone still writes the Excel
  workbook.
- **The cover shows the approval as the log shows it:** *Approved by … on … (D-NN)* only when an approval of that file
  by the PO or business owner is logged and the file still matches it; otherwise *In review*, *Draft*, *Marked
  Approved, but no approval is logged*, or *Changed after approval*. Ad-hoc drafts say *Ad-hoc draft*. The cover is in
  the feature's language (English or Vietnamese) and says the markdown is the source.
- **Engines:** `--engine auto` (default) uses pandoc when it is installed and falls back to the built-in converter if
  pandoc is missing or fails; `builtin` and `pandoc` force one. The built-in converter (`tools/mddocx.py`, standard
  library only) handles headings, paragraphs, nested lists, check boxes, tables, quotes, code and Mermaid source,
  rules, bold, italic, code, strike-through and links.
- **House template:** `.ba/local/templates/docs/reference.docx` (or `--reference <file>`) lends its styles; styles it
  lacks are added from BA Pipeline's own. With pandoc it is passed as `--reference-doc`.
- `/ba-docs` (new step 7), routing ("xuất BRD ra Word"), MANUAL §10, `reference/adhoc.md`, both READMEs and both user
  guides describe it. 13 new tests (234 in total).

### Changed
- The document-approval rule used by the *docs* check and the Word cover is one function (`doc_approvals`), so both
  always agree.

## 1.1.0 — 2026-12-03 — ad-hoc use

### Added
- **Two ways to work** (MANUAL §1a). The **pipeline** is the workflow as before. **Ad-hoc** runs one skill on its own
  on what the BA gives at the time — pasted text, files, a feature file to read — with no feature, stage card,
  prerequisites, gates, `ba turn` or audit trail. The content rules stay: no invented facts (gaps become `Q-`/`A-` in
  the draft), evidence labels, Gherkin with ≥ 3 AC, no vague words, business terms kept.
- **12 skills run ad-hoc:** intake, elicit, scope, model, stories, UX, spec, review (a defect list, not a gate), docs,
  UAT (test design only — never results), handoff (Lite) and discover. Start, next, refine, release, change, audit,
  profile and step stay workflow-only; asked ad-hoc, they say why and offer an alternative. Every stage file has an
  *Ad-hoc* block; the 12 skills' descriptions mention it so Kiro and other tools pick them for one-off requests.
- **Which way:** a named feature → pipeline; "ad-hoc", "làm nhanh", "không cần quy trình" or a project with no
  feature → ad-hoc; otherwise `.ba/config.json` → `usage`: `ask` (default — one question), `pipeline` or `adhoc`.
  `allow_adhoc: false` turns ad-hoc off (the PO's or business owner's decision). `install.py` writes `usage` and
  `allow_adhoc` into the config when missing, and never overwrites them.
- **Drafts:** `ba adhoc <skill> --topic "…"` gives the file (`adhoc/<date>-<skill>-<topic>.md`; `adhoc_dir` may move
  it, never inside `requirements/`), framed by the new `templates/adhoc.md` (the *Ad-hoc draft — not reviewed, not
  approved* banner, inputs as `SRC-` rows, open questions and assumptions, what is not covered). Ad-hoc never writes
  in a feature.
- **`ba check --file <path>`** checks one file on its own: banner, IDs defined in the file, ranges, Gherkin, table
  headers, ambiguity (inputs and questions exempt).
- **From draft to feature:** `/ba-intake` registers a draft as a *secondary* source and re-numbers its questions and
  assumptions into the register; nothing in a draft counts as approved.
- New reference page `reference/adhoc.md`; routing, the adapters' instruction files (CLAUDE.md, AGENTS.md, Copilot,
  Cursor, Gemini, Kiro steering), the Kiro Power's entry skill, both READMEs and both user guides explain the two
  ways. 19 new tests (221 in total).

## 1.0.0 — 2026-11-12 — BA Pipeline

First release under the new name, in a new repository (`Jessie1704/ba-pipeline`). The workflow, its rules and the
data formats are those of BA Guardian Angel 1.2.1; nothing in a project's requirements has to change.

### Changed
- **Name:** BA Guardian Angel → **BA Pipeline**. The commands stay `/ba-…` and `ba …`.
- **Kiro Power:** name and entry skill `ba-pipeline`; marker file `ba-pipeline.package`; import from
  `https://github.com/Jessie1704/ba-pipeline/tree/main/kiro-power`.
- **Generated files:** marker "generated by BA Pipeline", block `<!-- BA-PIPELINE:START -->`, Cursor rule
  `.cursor/rules/ba-pipeline.mdc`, Kiro steering `.kiro/steering/ba-pipeline.md`. Files and blocks written by BA Guardian
  Angel or BA Copilot are recognised and replaced in place; their old Cursor/Kiro files are removed.
- **Installer:** `.ba/config.json` records `product`. A project on BA Guardian Angel 1.x or BA Copilot 0.x updates to
  BA Pipeline 1.0.0 with `install.py update` (no `--force`: a predecessor's version numbers are not compared).
- Events log the tool as `ba-pipeline <version>`; "BA Pipeline" is one of the AI names that can't approve.

### Included (from BA Guardian Angel 1.2.1)
- 20 stages from intake to release (Define, Deliver, formal documents, learning an existing system), human gates per
  mode, an independent review, a live RTM, KPIs, status/dashboard/Excel, and a hash-chained audit trail.
- A self-contained Kiro Power and adapters for Claude Code, Codex/AGENTS.md, GitHub Copilot, Cursor, Gemini CLI and
  Kiro. 202 tests (4 new, for upgrading from BA Guardian Angel).

## Before BA Pipeline

### BA Guardian Angel 1.2.1 — 2026-11-12 — self-contained Kiro Power; independent review of 1.2.0

#### Changed
- **The Kiro Power is self-contained.** Import it (from GitHub: `…/tree/main/kiro-power`, or a folder) and call its
  skills: the workflow runs from the power's `package/` folder, the project keeps only its data. Every stage skill
  carries its playbook; the entry skill carries the operating manual and the routing table. A skill finds the
  package next to it, through `.ba/config.json` → `package`, or by the marker file `ba-guardian-angel.package`
  (PowerShell and shell commands given). `ba-setup` is now optional: it pins a copy in `.ba/`, which the skills then
  prefer. New `ba where [--save]`; `ba context` prints the workflow folder and the command to use.

#### Fixed (independent review of 1.2.0)
- **G1 Mode:** the rules use the latest mode change by the PO or business owner; editing the cell alone changes
  nothing and the *gates* check FAILs the mismatch; a cell with notes ("controlled · (PO, D-090)") or in Vietnamese
  ("Kiểm soát", "nhanh") is read correctly; a cell naming no mode FAILs.
- **G2 Gates table:** found by its columns or a heading naming Gates/Cổng; a missing table or a row without its stage
  number FAILs instead of being skipped.
- **G3 Names:** no prefix matches ("Nguyễn Thị" is nobody); a given name of two words matches only if no one else on
  the status page has it; one person per actor; role words are not actors (the log keeps `actor_resolved`); notes
  after a name ("- PO", "qua email") and names without diacritics are understood; forms of address are dropped only
  when two words remain ("Anh Tuấn" stays a name); the BA conflict needs the whole name.
- **G4 Kiro:** `TERM_PROGRAM=kiro` marks events as `via: assistant:kiro` (with the model); `ba approve` is refused there.
- G5 decision dates in dd/mm/yyyy; an undated decision can't close a gate. G6 `ba approve` needs a real terminal
  (a redirected stdin is refused); README wording says the tools detect, not prevent. G7 severity columns `Sev` /
  `Mức độ`; a Defects table without severity WARNs. G8 Vietnamese rejections ("không duyệt", "chưa đạt", "trả lại")
  never count as approvals. G9 Vietnamese mode words. G10 `install.py update --tools` adds tools instead of replacing
  them; `init` keeps settings from a power-mode `.ba/config.json`. G11 no hard-coded power path. G12
  `build_power.py` is not copied into projects or the power. G13 the example feature no longer carries the author's
  account name or session IDs (its audit chain was rebuilt).
- 23 new tests (198 in total).

### BA Guardian Angel 1.2.0 — 2026-11-12 — Kiro Power

#### Added
- **Kiro Power** in `kiro-power/` (Agent Plugins layout): `plugin.json`, `POWER.md` (Kiro's earlier power format),
  an entry skill `ba-guardian-angel` that routes any requirements request, a `ba-setup` skill with the package bundled
  in `scripts/package/` (installs into the open project with `install.py --tools kiro,agents-md --model …`), and one
  skill per stage pointing at the installed playbook. Descriptions are bilingual and within the 1,024-character
  limit of Agent Skills.
- `tools/build_power.py` builds the power from the package; `--check` reports a stale committed copy.
- 6 tests (175 in total), including installing a project from the bundled package.

### BA Guardian Angel 1.1.1 — 2026-11-12 — independent review of 1.1.0

Fixes the 5 Major and the proven Minor findings of the independent review of 1.1.0. No licence is granted any more
(all rights reserved).

#### Fixed
- **Approver identity** (N1, n11, n12): people are compared as whole names (NFC, forms of address such as "chị",
  "anh", "Mr" and "(role)" notes removed), a given name of two words or more ("Lan Anh"), the `STK-` ID resolved
  through *Stakeholders*, or "PO" / "business owner" resolved through *Governance* — never a fragment ("a", "An",
  "Thị"). A short BA name no longer blocks the PO. *Gate approvers* may map gates to people (`3,8,9: STK-02; 11:
  STK-05`); area owners approve only outside gates.
- **The rules of the game** (N2): `settings.changed` about the Mode or `human_gates` is a guarded event — only the PO
  or the business owner, with their own `D-`; the *gates* check accepts only such events; a `human_gates` config
  change needs a workspace event run by a person outside the AI tool.
- **Evidence for approvals** (N3): refs are IDs only; a guarded event must cite a `D-` from the *Decision log*
  decided by the actor (a source alone no longer counts); a gate's `D-` can't predate the latest `stage.started` of
  that stage; `approval.recorded` needs a feature.
- **Gate values** (N4, n8): *Gates* results must be canonical; "Đạt", "Pass", "Approved", "✅ Passed" FAIL and are
  still compared with the log; the dashboard uses the same reading. Review verdict, score and severities are read
  without markdown, emoji or case ("🔴 critical", "Blocker", "**Pass**"); Pass below 80 FAILs; a deferred Major
  needs the PO's or business owner's `D-`.
- **Relayed approvals** (RA): a human gate the AI tool relayed without a `SRC-` WARNs (FAILs in controlled mode).
  New `ba approve <feature> --gate | --doc | --mode --as <name> --decision D-NN`: refused inside an AI tool and
  without a terminal, the approver types their name; required for human gates in controlled mode; document
  approvals are pinned to the file's hash.
- RTM (n1, n2, n3): a 1.0 combined row keeps its result on the first test only; evidence must be a link, a file, a
  `SRC-`, a ticket or run ID (not "n/a", "see above", "tested 2026"); one `result.recorded` event per result with
  structured fields, and the check compares the *Result log* with them.
- Documents (n4): an approval must name the exact file, not be a rejection, come from the PO or business owner,
  and (with `ba approve`) the file must be unchanged since.
- Knowledge (n5): "đ" kept as "d" in folder names; a name with no Latin letters is refused; *Verified* needs a
  person and a date (ISO or dd/mm/yyyy).
- Routing (n6): "trạng thái" no longer maps to two stages; rows for status, dashboard, Excel, KPI, RTM and approvals.
- Audit fields (n7): inside an AI tool `BA_VIA=cli` is ignored; `model` is recorded only for what an AI tool ran;
  `session` reads `CLAUDE_CODE_SESSION_ID`; hook and sync records carry `reported_by` and `via`.
- Vietnamese ambiguity (n9): "họ và tên đầy đủ", "một - nhiều", "sớm nhất", "chuyển tiền nhanh", "số nguyên",
  "định kỳ lúc 02:00" are not flagged.
- UAT thresholds (n10): read in Vietnamese ("độ phủ 100, tỉ lệ đạt 95"); an unreadable value is "not set"; a passed
  gate 11 with thresholds not met FAILs.
- Template and migration (n14, m6): no example IDs in the status template; placeholder rows hidden; the 0.5 Scope
  gate wording migrates.
- `MANUAL.md` 22.4 KB → 20.8 KB: answer modes moved to `reference/answers.md`, enforcement details to
  `reference/audit.md`. 27 new tests (169 in total).

#### Removed
- The MIT licence file and its mentions; the v1.1.0 release and tag (v1.1.1 supersedes it).

### BA Guardian Angel 1.1.0 — 2026-11-12 — review fixes, formal documents, learning an existing system

Fixes every Major and most Minor findings of the independent review of 1.0, and adds BRD/URD/user guides,
`/ba-discover` and request routing.

#### Fixed (independent review of 1.0)
- **Human gates can't be bypassed** (M1): event types are checked against `reference/audit.md` (exact, lower case);
  `stage.*`/`gate.*` need a feature and a numbered stage; `approval.recorded`, `gate.passed` and `stage.skipped` on a
  human gate need an approver named in *Governance* (not the assistant — a wider list of AI names — and not the BA
  without an accepted role conflict) and refs to a `D-`/`SRC-` that exists; a cited `D-` must be the approver's own.
- **Check `gates`** (M2, R1): a *Gates* row that says Passed or Skipped needs its event in the log; 8 Review Passed
  needs a Pass in the score history; a Pass verdict with an open Critical FAILs; 9 Handoff Passed with a Critical or
  Major neither *Fixed* nor *Deferred (D-)* FAILs (defects table gets a *Status* column); a non-standard Mode needs a
  `settings.changed` event; `human_gates` in the config WARNs without a workspace event.
- **Handoff templates and check agree** (M3): every handoff template has the `## Skipped stages & known gaps` heading;
  the check reads only *Approach → Deliverables* and ignores `<…>` placeholder lines.
- **RTM** (M4, m3, m4, m5): one row per AC and test (1.0 combined rows are split); *Recorded by* can't be the assistant;
  *Evidence* must point somewhere; `Stale link` when a test left the QA pack; renamed AC (`~~AC-x~~ → AC-y`) keep
  their tests; a *Result log* keeps every recorded result and `ba rtm` logs `result.recorded` with the tester as actor.
- **Audit fields** (M6): `reported_by` on every event, `via` (`assistant:<tool>` from the tool's environment or
  `BA_VIA`, else `cli`), `install.py --model` writes the model to the config; controlled mode rejects placeholder
  model names; the manual says plainly what the log can and cannot prove.
- **KPIs** (M5, m9): pass rates are Pass / (Pass + Fail + Blocked); requirement completeness, AC testability, AI
  acceptance rate (`draft.reviewed`), AI unsupported claims; *UAT thresholds* set by the PO.
- Minor: Excel export escapes quotes and caps cells at 32,767 characters (m1); `status --html` creates its folder (m2);
  migration refreshes the old gate wording (m6); an empty `human_gates` list is respected (m8); Vietnamese ambiguity
  words normalised to NFC, with exceptions ("một số điện thoại", "trở nên") and more vague words (m10).

#### Added
- `/ba-docs` with `templates/docs/brd.md`, `urd.md`, `user-guide.md` (BRD and URD adapted from ba-workflow's
  `ba-doc-brd` / `ba-doc-urd`); documents in `requirements/<feature>/docs/`, read by the checks but never defining IDs;
  check `docs` (canonical review status; Approved needs an approval by a person; a user guide only describes AC whose
  RTM rows are Covered).
- `/ba-discover` and `ba discover <system>`: a workspace knowledge base `knowledge/<system>/` from
  `templates/knowledge/` (landscape and people, processes, rules `KB-`, data, glossary, open questions, onboarding
  brief), audited in the workspace log, listed by `ba context` with stale pages; intake cites verified pages.
- `reference/routing.md` (English and Vietnamese request examples) and the routing rule in MANUAL §0; adapters point
  to it. Event types `settings.changed`, `docs.generated`, `draft.reviewed`, `knowledge.updated`, `result.recorded`,
  `note`. 34 new tests (142 in total).

### BA Guardian Angel 1.0.0 — 2026-11-12 — BA Guardian Angel: Deliver phase, human gates, live RTM

BA Copilot 0.5 combined with the lifecycle and governance of [ba-workflow](https://github.com/kakama89/ba-workflow)
(Kiro Power `ba-agile-ai` by toaidx1, used with permission). See `RELEASE_NOTES.md` and `CREDITS.md`.

#### Added
- Stages `ba-refine` (10), `ba-uat` (11), `ba-release` (12) with templates `10-refinement.md`, `11-uat.md`,
  `12-release.md`; skip-impact rows; sprint-level Definition of Ready.
- `MANUAL.md` §1 phases (Define, Deliver), **modes** (quick · standard · controlled) and **language**; §4a AI
  guardrails; §8 step 5 human gates.
- Human gates enforced by `ba turn` / `ba audit event`: `gate.passed` on a human gate of the feature's mode and
  every `approval.recorded` need a named person as `actor` (not the assistant) and a `D-`/`SRC-` in `refs`.
  Per-mode lists in `HUMAN_GATES`, overridable with `.ba/config.json` → `human_gates`.
- Audit events record `reported_by`, `model` (event, `BA_MODEL` or config `model`) and `tool`; *controlled* mode
  requires `model`.
- `ba rtm` (live traceability matrix: one row per AC and version, tests from `handoff/qa-pack.md`, coverage computed,
  superseded rows when a tested AC changes), `ba kpi`, `ba status` (plain language, `--lang en|vi`, `--html`
  dashboard), `ba export` (Excel workbook, standard library only).
- Checks *rtm* and *handoff*; Vietnamese ambiguity words.
- `ba-start`: request types and routes, mode and language; `ba-change`: return-to-control-point table, CRs from UAT
  and sprints; `ba-handoff`: RTM, exports, human gate 9; `ba-review`: proven defects vs risks to verify, team
  walkthrough, human gate 8; reviewer: evidence per defect, categories, language.
- `core/README.vi.md` (Vietnamese user guide), `README.vi.md`, `RELEASE_NOTES.md`, `CREDITS.md`; Vietnamese trigger
  phrases in every stage description.
- Migrations: *Mode*, *Language*, gates 10–12. 23 new tests (108 in total).

#### Changed
- Renamed BA Copilot → BA Guardian Angel. Generated blocks use `BA-GUARDIAN` markers; a `BA-COPILOT` block is
  replaced in place and generated `ba-copilot.*` files are removed in favour of `ba-guardian.*`. The installer names
  pre-1.0 installs "BA Copilot".
- Review verdict decided by defects: Pass = no Critical, every Major fixed or owned with a date, score ≥ 80;
  Conditional = an unowned Major or 70–79; Fail = any Critical or < 70. Second reviewer near 70/80 and always in
  *controlled* mode.
- `ba context` shows the mode, the language, the human gates and (for stages 9–12) the RTM status.
- `rtm.md` is part of the feature's documents (ID and ambiguity checks read it). Exports go to `exports/`, outside
  features, so they are not audited as artifacts.

### BA Copilot 0.5.0 — 2026-11-05 — foundations, answer modes, lean context

From the Demo-BA pilot in Kiro (slow turns, success metrics never asked, no business owner or Culture-module
owner, questions answered in six trickling rounds). Three root causes, fixed at the root:

#### Added — foundations and governance (scope and MVP were decided without goals or a decider)
- MANUAL rules 3–4: **foundations before features** (problem and cost, success metrics with baseline and target,
  business owner, PO, an owner per area, hard constraints) and **who decides is recorded, not guessed**
  (escalation to the business owner, role conflicts when the BA is also PO, provisional decisions revisited).
- Priority **Decision-critical**: the answer changes scope, the MVP or who decides; blocks the Scope gate.
- `_status.md` → *Governance* table; *Decides on* column for stakeholders; `01-intake.md` → *Foundations*;
  `03-scope.md` in-scope *Owner* and *Profile* columns (goal or `mandatory: … (SRC-/D-)`) and an *MVP by value*
  table, the one place the release slice is recorded.
- Intake step 4b (foundation questions first), governance capture in step 4; Scope re-decides provisional
  decisions against the goals, area owners confirm, conflicts go to the business owner.
- `ba check` **governance** (business owner, PO and every named area have an owner — WARN before Scope, FAIL
  after; every goal's Metric, Baseline and Target filled, "unknown" needs a plan to measure; Foundations rows have
  a status; every `IS-` has a goal and an owner; role conflicts) and **audit** (every `D-` in the audit log, no unrecorded file change).
- Gap lenses 1–2, Definition of Ready, quality rubric and reviewer persona check foundations and governance.
  The scope-freeze card, `ba-next`, `ba-start` and the skip table all treat them as first-class, so they can't be
  parked or skipped unnoticed.
- `small-change` 1.1 relaxes the foundations: the PO stands in as business owner (the governance check accepts
  it), the success metric may be waived by the PO (`D-`), other teams' owners only when their area changes, no
  *MVP by value* table.

#### Added — answer modes (answers trickled through the chat)
- *Answer mode* preference: **walkthrough** (*Questions per message* at a time, default 5, with suggestions and a
  progress line "Questions 6–10 of 24", from a round fixed up front with `ba answers new --chat`; "★ for the
  rest" accepts the remaining suggestions) or **file**.
- `ba answers new <feature> [--who …] [--ids …]` writes a tick-box form `answers/round-NN.md`; the BA saves and
  says "done"; `ba answers read` prints the answers compactly and files the form as the next `SRC-`.
- **A round is complete before the first question**: the full sweep is finished first, follow-up questions go
  inside the options they depend on, questions raised mid-round join the next message if Blocking or
  Decision-critical and otherwise wait for the next round, Nice to know is parked. Editing artifacts in place
  ("done") is a first-class path.
- `ba answers read` handles every form in `answers/`, leaves blank ones in place, and reads answers written under
  an option. `ba answers new` notes questions already out in a form not read yet, and `--chat` numbers the round
  by priority, then person.

#### Changed — lean context and bookkeeping (≈ 29 KB always loaded, 72 KB artefacts re-read, 5–10 shell calls a turn)
- `ba turn <feature> --events <file|-> [--gate --stage …]`: one call per turn validates and logs all of the
  turn's events, rewrites the Open-items snapshot from the register and records file changes; `--gate` runs and
  logs `ba check`. Events are still logged every turn — only `ba check` moves to the gates.
- `ba context <feature> <stage>`: status, gates, governance, revisit triggers, open items, skip impact and only
  the profile sections the stage needs, in one read.
- `ba questions archive <feature>` moves answered questions and settled assumptions to `02-closed.md` (the
  register spans both files). Stored ready-to-send packs removed from `02-questions.md`.
- `MANUAL.md` 22.0 KB → 14.4 KB; details moved to `core/reference/` (`ids.md`, `audit.md`, `checks.md`).
  Generated instruction blocks are shorter (AGENTS.md block 3.7 KB → 2.6 KB) and point to `ba context`/`ba turn`; the
  stage table uses short phrases in the BA's own words.
- Stage files start with `ba context` and end with `ba turn`, instead of reading whole files and logging each
  event with its own command. Model, Stories and Spec name the sections they build on (plus the glossary);
  `ba context` gives drafting stages the open questions' text so they aren't written as facts. Checks run and
  are logged at the gate (`ba turn --gate`, Review included); quick unlogged `ba check --only …` while drafting.

Measured on a copy of Demo-BA (`msb-employee-services`): always-loaded instructions in Kiro 25.9 KB → 17.1 KB;
start-of-stage reads for Elicit / Scope / Stories ~ 97–99 KB → 10.0–15.6 KB plus targeted reads;
`02-questions.md` 37.5 KB → 22.9 KB after archiving; bookkeeping 5–10 commands a turn → 1.

#### Migration
- `install.py update` adds *Answer mode*, *Questions per message* and the *Governance* section (PO copied from the existing field) to every
  `_status.md`, and reminds you per feature to fill in the business owner and every area with its owner; `ba context`
  repeats it until an area is named. Features with no scope yet are also pointed to the foundation check. From Scope on, `ba check` fails without the business owner.
- 41 new tests (85 in total).

### BA Copilot 0.4.1 — 2026-10-27 — user guide

#### Added
- `core/README.md`: user guide for BAs — quick start, running stages in each tool, the journey, stage cards,
  working with stakeholders, profiles, quality and review, handoff, change requests, audit trail, folder map
  and ID cheat sheet, customising with `.ba/local/`, tips from the pilot, troubleshooting, installing.
  Installed into every project as `.ba/core/README.md`.

#### Changed
- Package `README.md` points BAs to the user guide first.

### BA Copilot 0.4.0 — 2026-10-26 — Kiro adapter

#### Added
- `kiro` adapter: `.kiro/steering/ba-copilot.md` (always included; pulls in the manual with `#[[file:…]]`) and one
  manual-inclusion steering file per stage (`#ba-intake`, `#ba-review`, …). Review in a new session; file
  changes recorded with `ba audit sync`. Install with `--tools kiro` (or `all`).
- Package is a git repository; releases are tagged `vX.Y.Z`. `core.autocrlf` must stay off so the example's
  hash-chained audit log keeps verifying after a clone.

### BA Copilot 0.3.0 — 2026-10-26 — installer

#### Added
- `install.py init | update | status` (Python 3.9+, standard library only):
  - `init` installs into `<project>/.ba/` (`core/`, `tools/`, `VERSION`), creates `.ba/local/` overrides and
    `.ba/config.json` (`ba_version` pin, `requirements_dir`, `tools`), generates the tool files, logs `ba.installed`.
  - `update` shows the changelog since the pinned version, replaces core and tools, keeps `.ba/local/` and the
    config, regenerates tool files, refuses downgrades without `--force`, logs `ba.updated`.
  - `status` reports versions, overrides, pending migrations and out-of-date generated files.
  - `--dry-run` previews init and update.
- Template migrations for `_status.md` (Preferences section, *Elicitation round*, *Revisit at* column), applied by
  init/update, recorded per feature with `ba audit sync` + `template.migrated`. Missing *Approach* sections are
  reported, not invented.
- `--from-legacy`: moves the original Claude-only layout (full-manual `CLAUDE.md`, `.claude/skills/ba-*`,
  `.claude/agents/requirements-reviewer.md`, `.claude/hooks/*.ps1`, root `templates/ checklists/ profiles/`,
  `glossary.md`) into `.ba/backup/legacy-<date>/`; keeps the glossary and any root-only profiles/templates in
  `.ba/local/`; lists files that differ from core for review; replaces the PowerShell hook with the Python one.
  Root folders count as legacy only when they hold BA Copilot's own marker files.
- 13 installer tests (43 in total).

### BA Copilot 0.2.0 — 2026-10-26 — adapters

#### Added
- `tools/adapters.py`: generates thin per-tool files pointing at `.ba/core/`:
  - **Claude Code** — `CLAUDE.md` block (imports the manual), 15 skills, `requirements-reviewer` sub-agent with
    read-only tools, `PostToolUse` hook running `ba audit hook` and deny rules (merged into `.claude/settings.json`).
  - **AGENTS.md** — managed block with the stage map, for Codex, Copilot's coding agent, Cursor, Jules and others.
  - **GitHub Copilot** — instructions block, 15 prompt files, reviewer custom agent.
  - **Cursor** — always-applied rule, 15 commands.
  - **Gemini CLI** — `GEMINI.md` block (imports the manual), 15 TOML commands.
- Safe regeneration: owned files carry a marker; user files are skipped; shared files get a managed block;
  settings are merged; a second run changes nothing; `--dry-run` previews.
- `adapters/CAPABILITIES.md`: capability table per tool, confidence in each generated format, and how the
  workflow degrades without commands, sub-agents or hooks.
- 11 adapter tests (30 in total), including running the generated Claude hook through bash.

### BA Copilot 0.1.0 — 2026-10-26 — first packaged version

Packaged from the Claude Code workspace where the workflow was built and piloted.

#### Changed
- Core is tool-neutral: `core/MANUAL.md` (was `CLAUDE.md`) and `core/stages/*.md` (were Claude Code skills).
  Tool-specific wording (sub-agent calls, "Bash tool", Write/Edit tools, `.claude/` paths) replaced by
  capabilities; §0 of the manual explains how any tool maps them.
- Independent review works without sub-agents: a new chat or another tool with a ready-to-paste prompt;
  same-conversation review caps the verdict at *Conditional*.
- Paths resolve `.ba/local/` before `.ba/core/`, so projects override templates, checklists and profiles
  without editing the core.
- Scripts ported from Windows PowerShell 5.1 to `tools/ba.py` (Python 3.9+, standard library only):
  `ba check`, `ba audit event | sync | verify | hook`. The audit log format and hash chain are unchanged, so
  logs written by the PowerShell scripts still verify.

#### Added
- `ba audit sync`: records file changes by hash at the end of each stage, for tools without post-edit hooks
  (and edits made outside any tool).

#### Lessons from the pilot (expense claims, fictional) that shaped 0.1.0
- **Drafting invents plausible facts** (bulk approve, fallback queues, retry times, dropped qualifiers such as
  "domestic" or "absent > 3 days"). → Grounding self-check in Stories and Spec, `ground` check, reviewer told
  to treat invented facts as Critical.
- **Fix rounds after a review invent facts too** (score fell 75 → 72). → Grounding re-check on changed lines
  before any re-review.
- **Status tracking drifted**: `_status.md` was written late and its counts were wrong. → Stage protocol step 0;
  `ba check status` compares the snapshot with the register.
- **Formatting hid open items** (`**Blocking** (…)` cells were missed). → Tables parsed by column name with
  markdown stripped; register values must start with a canonical word.
- **Lite runs were under-rated**: UX Lite logged as Medium where the rules made it Critical. → Adjusted
  severity on the stage card; Lite minimum-mitigation is a checklist.
- **Elicitation did not converge** (questions 33 → 57 over two rounds). → Round counter, scope-freeze card from
  round 3, PO bulk acceptance of Low assumptions.
- **Scores vary ±3 between independent reviewers.** → Defects tagged new / regression / previously missed;
  second reviewer near thresholds.
- **Holiday calendars break date maths.** → `workflow-approval` profile 1.1 asks for the business calendar.
- **Independent review caught what self-review missed** (policy breach, 11 November holiday, three scenarios
  without a When step) — keep it mandatory.
