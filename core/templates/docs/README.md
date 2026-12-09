# Document templates

`/ba-docs` copies one of these into `requirements/<feature>/docs/` and fills it from the feature's artifacts;
`ba export <feature> --doc <name>` makes the Word copy.

| Document | English | Tiếng Việt | 日本語 |
|----------|---------|------------|--------|
| BRD | `brd.md` | – | – |
| URD (use case by use case) | `urd.md` | `urd.vi.md` | `urd.ja.md` |
| User Story document | `user-story.md` | `user-story.vi.md` | `user-story.ja.md` |
| User guide | `user-guide.md` | – | – |

The language versions have the same sections in the same order. In every version the first column of *Document
information* stays in English (*Document*, *Version*, *Review status*): `ba check` and `ba export` read those rows.

## Diagrams (PlantUML)

A ```plantuml block is drawn by `ba export` into the Word copy, as SVG (Word 365: right-click → *Convert to Shape* to
edit it there) with a PNG fallback. The source, SVG and PNG of every diagram are kept in `exports/diagrams/`. The
markdown stays the source: a change made in Word is gone at the next export.

Install, once per computer:
1. Java 11 or later (e.g. https://adoptium.net).
2. `plantuml.jar` from https://plantuml.com/download, saved as `.ba/local/tools/plantuml.jar` in the project — or
   anywhere, with the environment variable `BA_PLANTUML` set to its path. A `plantuml` command on the PATH works too.
3. Optional: Graphviz (https://graphviz.org/download/). Without it PlantUML's own layout (Smetana) is used; Graphviz
   lays out large use case and class diagrams better.

Without PlantUML the Word copy shows the diagram's source and the export says what to install.

## House templates (.docx)

URD and User Story documents are written into a Word template, so the organisation's cover page, logo, headers,
footers and table of contents stay. `ba export` looks for, in this order:

1. `--template <file>` (or `--template none` for BA Pipeline's own cover)
2. `.ba/local/templates/docs/<doc>.<lang>.docx` — e.g. `urd.vi.md` → `urd.vi.docx`, `user-story.en.docx`
3. `.ba/local/templates/docs/<doc>.docx`
4. `.ba/local/templates/docs/house.docx` — one template for every document
5. `house.docx` here (neutral: no organisation's name or logo) — URD and User Story only; BRD and user guide keep
   BA Pipeline's own cover unless 1–4 give a template.

`.ba/local/` is the project's own folder: an organisation's template stays there and is never part of BA Pipeline.

### Making your organisation's template

1. Open the organisation's Word template (a `.doc` must be saved as `.docx` first: *File → Save As → Word Document*).
2. Keep the cover, the document-control tables you want to keep, the table of contents, headers and footers.
   Delete the sample content after them.
3. Where the document's content should go, type `{{BODY}}` alone in a paragraph.
4. Where a value should appear (cover, header, footer), type its placeholder:

| Placeholder | Value |
|-------------|-------|
| `{{TITLE}}` | the document's title (its first heading) |
| `{{DOCUMENT}}` | the document number (*Document* row, e.g. URD-expense-claims) |
| `{{VERSION}}` | the version (*Version* row) |
| `{{STATUS}}` | the approval as the log shows it (*Draft*, *Approved by … on …*) |
| `{{DATE}}` | the export date |
| `{{FEATURE}}` | the feature's folder name |
| `{{SOURCE}}` | the markdown file the copy was made from |
| `{{CONTENTS}}`, `{{PAGE}}` | "Contents" / "Page" in the document's language |

5. Save it as `.ba/local/templates/docs/urd.vi.docx` (or one of the names above).

Headings of the body use the template's *Heading 1–6* styles, so a table of contents built on headings picks them up;
Word asks to update fields when the file opens — answer *Yes*. `tools/house_template.py` rebuilds the neutral
`house.docx`.
