---
name: ba-discover
description: "Learn an existing system before (or between) features — for a BA joining a project that is already running, or before changing a legacy system. Builds a shared, sourced knowledge base in knowledge/<system>/ (system landscape and who knows what, current processes, business rules as they work today, key data, integrations, glossary, known problems, open questions) and a short onboarding brief, has the system owner confirm it, and lets every later feature cite it. Use when the BA says \"I'm new on this project\", \"how does the current system work?\", \"learn the existing system\", or before intake on a change to an existing system with little documentation. Tiếng Việt: tìm hiểu hệ thống đang chạy — BA mới vào dự án, xây kho kiến thức có nguồn về hệ thống cũ cho các feature sau dùng chung. Also runs ad-hoc, without a feature, on text or files the BA gives (draft in adhoc/). Dùng lẻ (ad-hoc) được, không cần feature."
metadata:
  version: "1.2.1"
  package: ba-pipeline
---

# ba-discover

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

# /ba-discover <system> — Learn the system that already exists

> **Start:** `ba discover <system>` (creates `knowledge/<system>/` from `templates/knowledge/` if it doesn't exist,
> or prints its status and what is stale), then `ba context <any-feature> ba-discover` if a feature is in progress.
> Events go to the workspace log: `ba audit event --type knowledge.updated --summary "<system>: …"` (no feature).
>
> **Ad-hoc** (MANUAL §1a — no feature named, or the BA says ad-hoc): skip `ba context`, the stage card, gates and
> `ba turn`; never write in a feature. Get the file from `ba adhoc ba-discover --topic "…"`, frame it with
> `templates/adhoc.md`, end with `ba check --file <path>`. **Input:** documents or notes about the existing system —
> ask if it is missing. **Keep:** landscape, processes, rules, data, glossary and open questions, status *Draft*.
> **Leave out:** the shared `knowledge/<system>/` base and its verification (move the notes there with
> `/ba-discover`). Details: `reference/adhoc.md`.

The knowledge base describes **what is**, not what should be. It belongs to the system, not to a feature: several
features and BAs read and extend it. Everything in it is sourced and dated like any requirement — an unverified
belief is an assumption, and "nobody knows" is a question for a named person.

## Steps

1. **Frame it (one message).** Which system or modules; why now (new BA, upcoming change, audit); depth: *orient*
   (one or two days: map and people) or *deep* (rules and data for an area about to change). Name the **system
   owner** who will confirm the result.

2. **Inventory the sources** in `knowledge/<system>/sources/` and `README.md` → *Sources* (`SRC-NN`): existing
   specs, user manuals, release notes, tickets and incident reports, screenshots of the running system, database or
   API schemas, configuration exports, process documents — each with its date, because old documents describe old
   behaviour. Real personal data is masked before it goes in (guardrail 9).

3. **Who knows what.** In `01-landscape.md` → *People*: for each module or process, the people who use it, run it,
   build it and own it, and what each can answer. This is the first thing a new BA needs and the most often missing.

4. **Read, then ask.** Draft from the sources: landscape (modules, users, volumes, integrations), main processes
   as they run today, business rules as the system applies them (`KB-NN`), key data entities, glossary, known
   problems and workarounds. Label every line **[Fact]** (`SRC-`), **[Assumption]**, **[Inference]** or
   **[Unknown]**. Turn the unknowns into questions in `06-open-questions.md`, grouped by the person who can answer,
   with options where you can — the same discipline as `/ba-elicit` (answer mode, rounds).

5. **Observe the running system** when possible: walk through the main tasks with a user (or a test
   environment) and note what the system really does; record differences from the documents as findings —
   "the manual says 3 approval levels, production has 2 (observed 2026-11-12 with Lan, SRC-07)". Behaviour seen
   beats documents; documents beat memory.

6. **Onboarding brief.** `README.md` → *In 10 minutes*: what the system is for, its parts, the five rules everyone
   trips on, who to ask about what, the open questions that matter. Written for the next BA, in the team's language.

7. **Confirmation.** The system owner (and area owners for their parts) review the knowledge base; each confirmed
   page gets *Verified by* and *Verified on*. Record it as a decision in `README.md` → *Decisions* and log
   `knowledge.updated` (summary: system, pages, verified by). Unconfirmed pages stay *Draft* and say so.

8. **Use it from features.** When a feature changes this system, `/ba-intake` registers the knowledge pages it
   relies on as sources (`SRC-NN: knowledge/<system>/03-rules.md, verified 2026-11-12`) and cites `KB-NN` rules in
   its own rules' *Source* column, so grounding still traces to a confirmed source. What a feature learns about the
   existing system goes back into the knowledge base (step 4 again) — not only into the feature.

9. **Keep it fresh.** `ba discover <system>` lists pages not verified for 180 days (or `.ba/config.json` →
   `knowledge_max_age_days`) as stale. A released feature that changed the system updates the affected pages in
   `/ba-release` step 6.

## Finish with
- **Done:** pages drafted or verified, open questions by person, the onboarding brief.
- **Needs your decision:** questions only the BA can route; who confirms which page.
- **Next step:** send the questions; when a change is requested, `/ba-start` — intake will cite the knowledge base.
