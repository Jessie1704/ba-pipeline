# Ad-hoc use — one skill, no pipeline

Summary in MANUAL §1a. Ad-hoc runs one skill on what the BA gives at the time — pasted text, files, a feature file to
read — and produces a draft. No feature folder, no stage card, no prerequisites, no gates, no `ba turn`, no audit
trail. The content rules stay.

## Pipeline or ad-hoc?

| The request | Use |
|-------------|-----|
| names a feature ("stories for expense-claims", "cho feature X") | pipeline |
| says "ad-hoc", "just draft", "no workflow", "one-off" / "làm nhanh", "dùng lẻ", "không cần quy trình", "ad-hoc" | ad-hoc |
| the project has no feature yet and the BA gives content to work on | ad-hoc |
| anything else | `.ba/config.json` → `usage`: **`ask`** (default) — one question: *"Ad-hoc draft, or part of feature `<slug>`?"* / *"Làm nhanh (ad-hoc) hay đưa vào feature `<slug>`?"*; `pipeline`; `adhoc` |

`ba adhoc` prints the settings. `allow_adhoc: false` (decided by the PO or business owner, for example on a controlled
project) turns ad-hoc off: `ba adhoc <skill>` refuses, and you offer the workflow instead.

## Skills that run ad-hoc

| Skill | Minimum input (ask for it if missing) | Draft contains (template) | Left out ad-hoc |
|-------|---------------------------------------|---------------------------|-----------------|
| `ba-intake` | notes, minutes, emails, tickets, documents | facts, actors, goals, pain points, constraints, contradictions (`01-intake.md`) | approach profile, governance, `sources/` copies |
| `ba-elicit` | a request, notes or a draft to question | gap-lens questions grouped by who can answer, with options and a recommendation (`02-questions.md`) | answer forms, rounds, the register; answers given in chat update the draft |
| `ba-scope` | the problem and who has it | problem, goals with metric (baseline and target, or a `Q-`), in and out of scope, assumptions, risks (`03-scope.md`) | the PO's confirmation; missing foundations are questions, not blockers |
| `ba-model` | a description of the process, object or roles | flows and states in PlantUML, roles and permissions, glossary (`04-model.md`) | coverage of an agreed scope |
| `ba-stories` | what the feature must do, for whom | epics, stories, ≥ 3 Gherkin AC each (happy, alternative, failure), proposed priority marked *PO to decide* (`05-stories.md`) | estimates (never), story map against a scope |
| `ba-ux` | stories or a description of the screens | screen list, text wireframes, all states (empty, loading, error, no permission), microcopy (`06-ux.md`) | the prototype unless asked |
| `ba-spec` | stories, rules or a description | business rules with a Source column (`SRC-`/`A-`), fields, messages, measurable NFRs (`07-spec.md`) | integration contracts nobody described (listed under *Not covered*) |
| `ba-review` | the document to review (pasted, a file, or a feature's file — read only) | defects by severity with fixes and a score (`08-review.md`), marked *not a gate* | the gate; a fresh-context reviewer is used when the tool has one, otherwise the draft says it was reviewed in the same conversation |
| `ba-docs` | the type (BRD, URD, User Story, user guide), the language and the sources | the document from its template (`docs/`), gaps named, status *Draft* | approval and the document check of a feature |
| `ba-uat` | AC or stories | test scenarios and cases (`TS-`): steps, data, expected result (`handoff/qa-pack.md`) | results, the RTM, the acceptance decision — never write a result |
| `ba-handoff` | stories and spec | agent brief or QA pack, *Lite* (`handoff/`) | the PO approval, traceability to goals |
| `ba-discover` | documents or notes about the existing system | knowledge notes: landscape, processes, rules, data, glossary, open questions (`knowledge/`), status *Draft* | the shared `knowledge/<system>/` base and its verification — move them there with `/ba-discover` |

## Workflow only

| Skill | Why | Offer instead |
|-------|-----|---------------|
| `ba-start` | creates a feature | for one piece of work, name the skill (stories, spec…) |
| `ba-next` | reads a feature's progress | ad-hoc work has no next step — ask what the BA needs |
| `ba-refine` | needs the team's estimates and the Definition of Ready | `ba-review` ad-hoc for an INVEST check |
| `ba-release` | reconciles a feature's scope with its RTM | `ba-docs` ad-hoc (user guide) or release notes drafted in chat, marked AI draft |
| `ba-change` | measures a change against an approved feature | `ba-scope` or `ba-spec` ad-hoc on the changed part |
| `ba-audit` | reads a feature's audit trail | — (ad-hoc work is not logged) |
| `ba-profile` | changes the project's governed profiles | — |
| `ba-step` | runs a stage a feature's approach adds | — |

`ba-help` works the same either way: it reads the routing table and writes nothing.

## The draft

1. `ba adhoc <skill> --topic "<a few words>"` → the file to write (`adhoc/<date>-<skill>-<topic>.md`; folder set by
   `adhoc_dir`, never inside `requirements/`).
2. Frame it with `templates/adhoc.md`: the banner, *Inputs* (each input a `SRC-` row), the skill's sections,
   *Open questions and assumptions* (`Q-`, `A-` numbered within the draft), *Not covered*, *Next steps*.
3. Show the result in the chat too. If the BA says not to save, answer in the chat only (still with the banner).
4. `ba check --file <path>`: banner, IDs defined in the draft, no ID ranges, Gherkin, table headers, ambiguity. Fix
   every FAIL; mention the WARNs.
5. A Word copy, if the BA wants one: `ba export --file <path>` (`exports/<draft name>.docx`, the cover says *Ad-hoc
   draft*).
6. Running the skill again on the same topic updates the same draft (rule 8 of MANUAL §4a); a new topic gets a new
   file.

## From ad-hoc to the pipeline

A draft is input, never approved work. `/ba-intake <feature>` registers it as a source (`sources/SRC-NN-…`); its
questions and assumptions are re-numbered into the feature's register, and every stage re-checks what it takes from
it.
