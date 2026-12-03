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
