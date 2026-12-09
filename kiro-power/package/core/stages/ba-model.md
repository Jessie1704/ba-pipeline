---
name: ba-model
description: Model a requirements feature — business process flows (as-is and to-be), entity state machines, domain/data model, roles and permissions matrix, and feature glossary — as PlantUML diagrams plus text in 04-model.md. Use after scope is drafted, or when the BA needs to visualise how the process, data or permissions work. Tiếng Việt: mô hình hoá quy trình, trạng thái, dữ liệu, vai trò và phân quyền. Also runs ad-hoc, without a feature, on text or files the BA gives (draft in adhoc/). Dùng lẻ (ad-hoc) được, không cần feature.
---

# /ba-model — Make the system visible

> **Start:** `ba context <slug> ba-model` (instead of reading whole files), then the stage card (MANUAL §8).
> Each turn ends with `ba turn <slug> --events …`; the stage ends with `ba turn … --gate --stage "4 Model"`.
>
> **Ad-hoc** (MANUAL §1a — no feature named, or the BA says ad-hoc): skip `ba context`, the stage card, gates and
> `ba turn`; never write in a feature. Get the file from `ba adhoc ba-model --topic "…"`, frame it with
> `templates/adhoc.md`, end with `ba check --file <path>`. **Input:** a description of the process, the business
> object or the roles — ask if it is missing. **Keep:** flows and states in PlantUML, roles and permissions,
> glossary. **Leave out:** coverage of an agreed scope. Details: `reference/adhoc.md`.

Models are where most hidden gaps surface: every arrow, state and permission cell forces a question.

## Steps

1. Start from `ba context <slug> ba-model` (status, decisions to revisit, open items, and §4 *Model* of every
   active profile). Then read only what the model is built on: `03-scope.md` → *In scope* and *Goals*,
   `01-intake.md` → *Actors*, the process facts and *Terms for glossary*, `glossary.md`, and the decisions those
   cite. The open questions listed by `ba context` are not settled: model them as open (`Q-`), never as facts.
   Each profile's §4 says which diagrams matter (e.g. sequence diagrams for API, context diagram for integration, job flow
   for batch, lineage for data, human-in-the-loop flow for AI). Produce those in addition to, or instead of,
   the defaults below, as the profile states.
2. Build `04-model.md` from `templates/04-model.md`:

   **a. Process flows** (PlantUML activity diagram, one per main scenario)
   - As-is (only if changing an existing process) and to-be.
   - Swimlanes by actor (`|Actor|`). Mark system steps vs manual steps.
   - Every decision diamond has *all* outcomes drawn, including "invalid / timeout / cancelled".
   - Below each diagram: numbered step table (step, actor, action, rule refs `BR-`, notes).

   **b. State machines** (PlantUML state diagram) for every entity with a lifecycle
   (order, request, application, account…). List each transition: from → to, trigger, who, guard rule.
   Ask: can it go back? be cancelled? expire? what's terminal?

   **c. Domain model** (PlantUML class diagram, attributes only, multiplicities on the links) — business entities, key attributes,
   relationships with cardinality. Business view, not database design.

   **d. Roles & permissions matrix** — rows = actions, columns = roles, cells = Allow / Deny / Own only /
   Approval needed. Every empty cell is a question.

   **e. Feature glossary** — new terms; check against `glossary.md` for conflicts.

3. **Gap sweep from the models** — for every unexplained arrow, missing outcome, unreachable or dead-end
   state, empty permission cell, or cardinality nobody stated → add a `Q-` to `02-questions.md`
   (or an `A-`), and mention it in your summary.
4. Validate PlantUML syntax mentally: every block is a complete `@startuml … @enduml`; quote names with spaces
   or punctuation and give them an ASCII alias (`actor "Khách hàng" as KH`, `class "Order line" as OrderLine`);
   activity steps end with `;`; every `if` has its `endif`. `ba export` draws the blocks into Word copies
   (`/ba-docs`); a 04-model.md written earlier with Mermaid still works — its blocks are shown as source.

## Gate
Every in-scope item `IS-` appears in at least one flow; every entity with status has a state machine;
permissions matrix has no empty cells (answered or assumed).

## Finish with
- **Done:** diagrams created, new questions found by modelling.
- **Needs your decision:** top 3 modelling questions with recommended answers.
- **Next step:** `/ba-stories`.
