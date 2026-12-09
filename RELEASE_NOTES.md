# BA Pipeline 1.3.0 — release notes

**Date:** 2026-12-09 · **Tag:** `v1.3.0` · **Upgrades from:** 1.x, BA Guardian Angel 1.x and BA Copilot 0.x · Tiếng
Việt bên dưới.

- **Diagrams in Word.** `ba export` draws ` ```plantuml ` blocks into the Word copy (SVG, editable in Word 365 with
  *Convert to Shape*, plus a PNG fallback) and keeps each diagram's source, SVG and PNG in `exports/diagrams/`.
  Needs PlantUML (`BA_PLANTUML`, `.ba/local/tools/plantuml.jar` + Java, or a `plantuml` command); Graphviz is
  optional. Without PlantUML the copy shows the diagram's source and the export says how to install it.
- **Diagrams are PlantUML everywhere:** `/ba-model`, `/ba-ux`, the model and UX templates, the profiles and the
  handoff brief. Mermaid blocks in existing features still export, as source.
- **New User Story document** (`/ba-docs user-story`) and a **URD rewritten use case by use case** (specification
  table, activity diagram with swimlanes, sequence diagram, NFR checklist).
- **English, Vietnamese and Japanese** for URD and User Story: `/ba-docs … --lang vi|en|ja`, `ba export --lang`.
- **House Word templates:** URD and User Story go into your organisation's .docx (cover, logo, headers, footers,
  table of contents kept) through `{{BODY}}`, `{{TITLE}}`, `{{VERSION}}`… placeholders. Put it in
  `.ba/local/templates/docs/` or pass `--template`; see `core/templates/docs/README.md`.
- **Updating:** Kiro → Powers → BA Pipeline → *Check for updates*; a project pinned in `.ba/` →
  `python ba-pipeline/install.py update --target <project>`.
- 256 tests (17 new).

---

# BA Pipeline 1.3.0 — ghi chú phát hành (tiếng Việt)

**Ngày:** 09/12/2026 · **Tag:** `v1.3.0` · **Nâng cấp từ:** 1.x, BA Guardian Angel 1.x và BA Copilot 0.x

- **Sơ đồ trong file Word.** `ba export` vẽ các khối ` ```plantuml ` vào bản Word (dạng SVG, sửa được trong Word 365
  bằng *Convert to Shape*, kèm PNG dự phòng) và lưu mã nguồn, SVG, PNG của từng sơ đồ trong `exports/diagrams/`.
  Cần cài PlantUML (`BA_PLANTUML`, `.ba/local/tools/plantuml.jar` + Java, hoặc lệnh `plantuml`); Graphviz không bắt
  buộc. Nếu chưa có PlantUML, bản Word hiện mã nguồn sơ đồ và lệnh export báo cách cài.
- **Mọi sơ đồ chuyển sang PlantUML:** `/ba-model`, `/ba-ux`, template model và UX, các profile và handoff brief. Khối
  Mermaid trong feature cũ vẫn export được (hiện dạng mã nguồn).
- **Thêm tài liệu User Story** (`/ba-docs user-story`) và **viết lại URD theo từng use case** (bảng đặc tả, activity
  diagram có swimlane, sequence diagram, checklist yêu cầu phi chức năng).
- **Ba ngôn ngữ** Anh, Việt, Nhật cho URD và User Story: `/ba-docs … --lang vi|en|ja`, `ba export --lang`.
- **Template Word của đơn vị:** URD và User Story được ghi vào file .docx của đơn vị (giữ trang bìa, logo, header,
  footer, mục lục) qua các placeholder `{{BODY}}`, `{{TITLE}}`, `{{VERSION}}`… Đặt file vào
  `.ba/local/templates/docs/` hoặc dùng `--template`; xem `core/templates/docs/README.md`.
- **Cập nhật:** Kiro → Powers → BA Pipeline → *Check for updates*; dự án đã cài cố định trong `.ba/` →
  `python ba-pipeline/install.py update --target <dự-án>`.
- 256 test (17 test mới).

---

# BA Pipeline 1.2.1 — release notes

**Date:** 2026-12-03 · **Tag:** `v1.2.1` · Tiếng Việt bên dưới.

- **Kiro *Check for updates* works.** Kiro's update pulls its own copy of the repository and failed because that copy
  has no git author. The power now gives that copy a neutral author whenever it is used, so the next *Check for
  updates* goes through. Only Kiro's copy of this power is changed — never your git settings.
- **Updating to 1.2.1 itself:** if *Check for updates* does nothing, run once (PowerShell), then check again:
  `git -C "$env:USERPROFILE\.kiro\powers\repos\kiro-power" config user.name "Kiro power updater"` and the same with
  `user.email "kiro-power-updater@localhost"` (macOS/Linux: `git -C ~/.kiro/powers/repos/kiro-power config …`). From
  then on it is automatic.
- 239 tests (5 new).

---

# BA Pipeline 1.2.1 — ghi chú phát hành (tiếng Việt)

- **Nút *Check for updates* trong Kiro đã chạy được.** Khi cập nhật, Kiro chạy pull trên bản sao repo của nó và bị lỗi
  vì bản sao đó không có tên tác giả git. Giờ mỗi khi được dùng, power tự đặt một tên trung tính cho bản sao đó, nên
  lần *Check for updates* sau sẽ chạy. Chỉ bản sao của power này bị thay đổi — không đụng cấu hình git của bạn.
- **Để lên chính bản 1.2.1:** nếu bấm *Check for updates* không có tác dụng, chạy một lần lệnh trên (PowerShell) rồi
  bấm lại. Từ đó về sau sẽ tự động.
- 239 test (5 test mới).

---

# BA Pipeline 1.2.0 — release notes

**Date:** 2026-12-03 · **Tag:** `v1.2.0` · **Upgrades from:** 1.x, BA Guardian Angel 1.x and BA Copilot 0.x · Tiếng
Việt bên dưới.

## Highlights

- **Word copies of the BRD, URD and user guide.** Say *"export the BRD to Word"*; the AI runs
  `ba export <feature> --doc brd` → `exports/<feature>-brd-v<version>.docx`. `--docs` exports every document;
  `--file <path>` exports any markdown file, such as an ad-hoc draft. `ba export <feature>` alone still writes Excel.
- **A cover you can trust:** it shows the approval as the log shows it — approved by whom, when and by which decision
  — or *In review*, *Draft*, *Changed after approval*. The markdown stays the source; edit it, not the Word copy.
- **Your house look:** put a document in your Word template at `.ba/local/templates/docs/reference.docx`; headings,
  text and tables take its styles.
- **No installation needed:** a built-in converter (Python standard library). If pandoc is installed it is used
  automatically for a richer result.
- **234 tests** (13 new).

## Upgrading

- **Kiro Power:** Powers → BA Pipeline → *Check for updates* → *Install updates*.
- **Installed copy:** `python ba-pipeline/install.py update --target <project>`, then a new chat session.

## Known limitations

- The built-in converter doesn't copy a template's headers, footers, logos, or numbered heading styles, and shows
  Mermaid diagrams as their source text; pandoc gives a richer result where it is installed (diagrams also stay as
  source).
- Word copies are one-way: changes made in Word don't flow back to the markdown.
- Exporting is not logged; the approval that counts is the one on the markdown file.

---

# BA Pipeline 1.2.0 — ghi chú phát hành (tiếng Việt)

**Ngày:** 03/12/2026 · **Tag:** `v1.2.0` · **Nâng cấp từ:** 1.x, BA Guardian Angel 1.x và BA Copilot 0.x

## Điểm chính

- **Bản Word của BRD, URD và hướng dẫn sử dụng.** Nói *"xuất BRD ra Word"*; AI chạy `ba export <feature> --doc brd`
  → `exports/<feature>-brd-v<phiên-bản>.docx`. `--docs` xuất mọi tài liệu; `--file <đường-dẫn>` xuất một file markdown
  bất kỳ, ví dụ bản nháp ad-hoc. `ba export <feature>` không kèm tuỳ chọn vẫn xuất Excel như cũ.
- **Trang bìa đáng tin:** ghi trạng thái duyệt theo đúng log — ai duyệt, ngày nào, theo quyết định nào — hoặc *Đang
  review*, *Bản nháp*, *Đã sửa sau khi duyệt*. File markdown vẫn là bản gốc; sửa trên markdown, không sửa bản Word.
- **Giao diện công ty:** lưu một tài liệu theo mẫu Word công ty thành `.ba/local/templates/docs/reference.docx`;
  heading, đoạn văn và bảng sẽ dùng style của mẫu.
- **Không cần cài thêm:** có sẵn bộ chuyển đổi (thư viện chuẩn của Python). Máy đã cài pandoc thì tool tự dùng pandoc
  để ra kết quả đẹp hơn.
- **234 test** (13 test mới).

## Nâng cấp

- **Kiro Power:** Powers → BA Pipeline → *Check for updates* → *Install updates*.
- **Bản đã cài vào dự án:** `python ba-pipeline/install.py update --target <dự-án>`, rồi mở phiên chat mới.

## Giới hạn đã biết

- Bộ chuyển đổi có sẵn không chép header, footer, logo hay kiểu đánh số heading của mẫu, và hiển thị sơ đồ Mermaid
  dưới dạng mã nguồn; pandoc cho kết quả đẹp hơn nếu máy có cài (sơ đồ vẫn ở dạng mã nguồn).
- Bản Word là một chiều: sửa trên Word không cập nhật ngược vào markdown.
- Việc xuất file không ghi vào audit trail; phê duyệt có giá trị là phê duyệt trên file markdown.

---

# BA Pipeline 1.1.0 — release notes

**Date:** 2026-12-03 · **Tag:** `v1.1.0` · **Upgrades from:** 1.0.0, BA Guardian Angel 1.x and BA Copilot 0.x ·
Tiếng Việt bên dưới.

## Highlights

- **Use one skill on its own (ad-hoc).** Say *"ad-hoc"* and give the input: *"Ad-hoc: write user stories for this"*,
  *"review this BRD"*, *"test cases for these AC"*. The AI runs that skill without a feature, stage order or gates,
  and writes a marked draft to `adhoc/` and the chat. The content rules stay — gaps become questions in the draft,
  Gherkin has at least three AC, vague words are flagged — and `ba check --file` checks the draft.
- **12 skills run ad-hoc:** intake, elicit, scope, model, stories, UX, spec, review, docs, UAT test design, handoff
  (Lite), discover. Start, next, refine, release, change, audit, profile and step need a feature.
- **When a request doesn't say which way,** the AI asks once (`.ba/config.json` → `usage`: `ask` by default, or
  `pipeline` / `adhoc`). A project can turn ad-hoc off with `allow_adhoc: false`.
- **From draft to feature:** give the draft to `/ba-intake` as a source; the workflow re-checks it.
- **221 tests** (19 new).

## Upgrading

- **Kiro Power:** Powers → BA Pipeline → *Check for updates* → *Install updates*.
- **Installed copy:** `python ba-pipeline/install.py update --target <project>` (adds `usage: ask` and
  `allow_adhoc: true` to `.ba/config.json` if they are missing; your values are kept). Start a new chat session so the
  AI tool loads the new instructions.

## Known limitations

- Ad-hoc drafts are not in the audit trail by design: who asked for what is not recorded until a draft enters a
  feature through `/ba-intake`.
- Whether the AI recognises "ad-hoc" in every phrasing depends on the tool; naming it ("ad-hoc", "làm nhanh") or the
  feature always works.
- Earlier limitations (no field experience yet, the Kiro Power not yet run by the maintainers inside Kiro, the tools
  detect but can't prove a spoken approval) still apply — see 1.0.0 below.

---

# BA Pipeline 1.1.0 — ghi chú phát hành (tiếng Việt)

**Ngày:** 03/12/2026 · **Tag:** `v1.1.0` · **Nâng cấp từ:** 1.0.0, BA Guardian Angel 1.x và BA Copilot 0.x

## Điểm chính

- **Dùng lẻ một skill (ad-hoc).** Nói *"ad-hoc"* hoặc *"làm nhanh"* và đưa input: *"Ad-hoc: viết user story cho đoạn
  này"*, *"review giúp BRD này"*, *"viết test case cho các AC này"*. AI chạy đúng skill đó, không cần feature, không
  theo thứ tự stage, không có cổng, và ghi bản nháp có đánh dấu vào `adhoc/` và chat. Quy tắc nội dung vẫn giữ — chỗ
  thiếu thành câu hỏi trong bản nháp, Gherkin ít nhất ba AC, từ mơ hồ bị cảnh báo — và `ba check --file` kiểm tra bản
  nháp.
- **12 skill dùng lẻ được:** intake, elicit, scope, model, stories, UX, spec, review, docs, thiết kế test UAT, handoff
  (Lite), discover. Start, next, refine, release, change, audit, profile và step cần có feature.
- **Khi yêu cầu không nói rõ,** AI hỏi một câu (`.ba/config.json` → `usage`: mặc định `ask`, hoặc `pipeline` /
  `adhoc`). Dự án có thể tắt ad-hoc bằng `allow_adhoc: false`.
- **Từ bản nháp vào feature:** đưa bản nháp cho `/ba-intake` như một nguồn; quy trình kiểm tra lại.
- **221 test** (19 test mới).

## Nâng cấp

- **Kiro Power:** Powers → BA Pipeline → *Check for updates* → *Install updates*.
- **Bản đã cài vào dự án:** `python ba-pipeline/install.py update --target <dự-án>` (thêm `usage: ask` và
  `allow_adhoc: true` vào `.ba/config.json` nếu chưa có; giá trị bạn đã đặt được giữ nguyên). Mở phiên chat mới để
  công cụ AI nạp hướng dẫn mới.

## Giới hạn đã biết

- Bản nháp ad-hoc không ghi vào audit trail (chủ ý): ai yêu cầu gì chỉ được ghi lại khi bản nháp vào feature qua
  `/ba-intake`.
- AI có nhận ra "ad-hoc" trong mọi cách diễn đạt hay không tuỳ công cụ; nói rõ ("ad-hoc", "làm nhanh") hoặc nêu tên
  feature thì luôn đúng.
- Các giới hạn của 1.0.0 (chưa dùng thực tế, power chưa được chạy thử trong Kiro bởi người phát triển, công cụ phát
  hiện nhưng không chứng minh được một phê duyệt bằng lời) vẫn còn — xem bên dưới.

---

# BA Pipeline 1.0.0 — release notes

**Date:** 2026-11-12 · **Tag:** `v1.0.0` · **Upgrades from:** BA Guardian Angel 1.x and BA Copilot 0.x · Tiếng Việt bên
dưới.

BA Pipeline is the new name of BA Guardian Angel, in a new repository. The workflow is that of BA Guardian Angel 1.2.1:
the same stages, rules, checks and data formats. Older releases are described in [CHANGELOG.md](CHANGELOG.md).

## What it is

AI-assisted business analysis from the first request to the release, with the BA and the approvers deciding:

- **20 stages**, `/ba-start` to `/ba-release`: intake, gap hunting, scope, models, stories, UX, spec, an independent
  review, handoff packs, refinement, UAT and release; `/ba-docs` for BRD, URD and user guides; `/ba-discover` for a BA
  learning an existing system. Plain requests in English or Vietnamese are routed to the right stage.
- **Human gates** closed by the named approver, per mode (quick · standard · controlled), checked against the log.
- **Checks and traceability:** `ba check` (IDs, ambiguity, Gherkin, gates, RTM, documents…), a live RTM with evidence
  for every result, KPIs, a plain-language status, a dashboard and an Excel export.
- **A tamper-evident audit trail** of who did what, from which AI tool and model, citing which decision.
- **Runs in** Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI and Kiro — in Kiro as a power, without installing.

## Get started

- **Kiro:** Powers → Add Custom Power → Import power from GitHub →
  `https://github.com/Jessie1704/ba-pipeline/tree/main/kiro-power`. Then describe your work or call `/ba-start`.
- **Other tools:** `git clone --branch v1.0.0 https://github.com/Jessie1704/ba-pipeline.git ba-pipeline`, then
  `python ba-pipeline/install.py init --target <project> --tools claude,agents-md --model <AI model>`.
- Python 3.9+ is needed (standard library only).

## Upgrading from BA Guardian Angel or BA Copilot

```bash
python ba-pipeline/install.py update --target <project> --model <AI model>
```

- Your requirements, decisions and audit logs are kept as they are; generated files are renamed (`ba-pipeline.mdc`,
  `ba-pipeline.md` steering, the `BA-PIPELINE` block) and the old ones removed.
- In Kiro, remove the old *BA Guardian Angel* power and import the new URL above; a project that saved the old power
  folder in `.ba/config.json` → `package` finds the new one again with `ba where --save`.

## Known limitations

- Piloted only on a fictional feature with simulated stakeholders; the delivery stages, `/ba-docs` and `/ba-discover`
  have tested tooling but no field experience yet.
- The Kiro Power has not yet been run inside Kiro by the maintainers; how the agent finds the power's folder is the
  main thing to watch (the skills fall back to a search command).
- The tools detect and flag; they can't prove a person said yes in a meeting — keep approvals (emails, minutes) as
  sources.
- Excel export is one-way; BRD and URD are markdown (convert them with your document tool).

---

# BA Pipeline 1.0.0 — ghi chú phát hành (tiếng Việt)

**Ngày:** 12/11/2026 · **Tag:** `v1.0.0` · **Nâng cấp từ:** BA Guardian Angel 1.x và BA Copilot 0.x

BA Pipeline là tên mới của BA Guardian Angel, ở một repo mới. Quy trình giữ nguyên như BA Guardian Angel 1.2.1: cùng
các stage, quy tắc, kiểm tra và định dạng dữ liệu. Các bản cũ được ghi trong [CHANGELOG.md](CHANGELOG.md).

## Công cụ làm gì

Phân tích nghiệp vụ có AI hỗ trợ từ yêu cầu đầu tiên đến phát hành; BA và người phê duyệt là người quyết định:

- **20 stage**, từ `/ba-start` đến `/ba-release`: tiếp nhận, săn khoảng trống, phạm vi, mô hình, user story, UX, spec,
  review độc lập, gói bàn giao, refinement, UAT và phát hành; `/ba-docs` cho BRD, URD và hướng dẫn sử dụng;
  `/ba-discover` cho BA mới tìm hiểu hệ thống đang chạy. Câu yêu cầu thông thường bằng tiếng Việt hay tiếng Anh đều
  được chuyển đến đúng stage.
- **Cổng do con người đóng** theo người phê duyệt được nêu tên, theo chế độ (quick · standard · controlled), đối chiếu
  với log.
- **Kiểm tra và truy vết:** `ba check`, RTM sống có bằng chứng cho mọi kết quả, KPI, báo cáo tình trạng bằng lời
  thường, dashboard và file Excel.
- **Audit trail chống sửa** ghi ai làm gì, từ công cụ AI và model nào, dựa trên quyết định nào.
- **Chạy trong** Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI và Kiro — trong Kiro là một power, không cần
  cài.

## Bắt đầu

- **Kiro:** Powers → Add Custom Power → Import power from GitHub →
  `https://github.com/Jessie1704/ba-pipeline/tree/main/kiro-power`. Sau đó mô tả việc cần làm hoặc gọi `/ba-start`.
- **Công cụ khác:** `git clone --branch v1.0.0 https://github.com/Jessie1704/ba-pipeline.git ba-pipeline`, rồi
  `python ba-pipeline/install.py init --target <dự-án> --tools claude,agents-md --model <model AI>`.
- Máy cần Python 3.9+ (chỉ dùng thư viện chuẩn).

## Nâng cấp từ BA Guardian Angel hoặc BA Copilot

```bash
python ba-pipeline/install.py update --target <dự-án> --model <model AI>
```

- Requirements, quyết định và audit log giữ nguyên; các file sinh ra được đổi tên (`ba-pipeline.mdc`, steering
  `ba-pipeline.md`, khối `BA-PIPELINE`) và file cũ bị xoá.
- Trong Kiro, gỡ power *BA Guardian Angel* cũ và import URL mới ở trên; dự án nào đã lưu thư mục power cũ trong
  `.ba/config.json` → `package` thì chạy `ba where --save` để tìm lại.

## Giới hạn đã biết

- Mới chạy thử trên feature hư cấu với stakeholder giả lập; các stage giao hàng, `/ba-docs` và `/ba-discover` đã có
  test cho công cụ nhưng chưa có kinh nghiệm thực tế.
- Power chưa được chạy thử trong Kiro bởi người phát triển; điểm cần theo dõi là cách agent tìm thư mục của power
  (skill có lệnh tìm kiếm dự phòng).
- Công cụ phát hiện và cảnh báo; không chứng minh được một người đã đồng ý trong cuộc họp — hãy lưu email, biên bản
  phê duyệt làm nguồn.
- Xuất Excel một chiều; BRD và URD ở dạng markdown (chuyển đổi bằng công cụ soạn thảo).
