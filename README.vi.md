# BA Pipeline

*Trước đây là BA Guardian Angel (1.0 – 1.2.1); dự án đang dùng bản đó hoặc BA Copilot nâng cấp tại chỗ — xem release notes.*

Quy trình phân tích nghiệp vụ (BA) có AI hỗ trợ, chạy ngay trong công cụ AI bạn đang dùng, từ yêu cầu đầu tiên
đến khi phát hành. Bộ công cụ biến đầu vào lộn xộn thành **requirements sẵn sàng để build, dễ phê duyệt, dễ đọc**,
rồi giúp chứng minh — bằng bằng chứng — rằng sản phẩm build ra khớp với requirements. AI soạn nháp, kiểm tra và ghi
lại; **con người quyết định**: cổng (gate) thuộc về một người chỉ được đóng dựa trên quyết định đã ghi nhận của
chính người đó. Công cụ phát hiện và cảnh báo những gì không khớp — không làm cho gian lận trở thành bất khả thi:
hãy lưu bằng chứng phê duyệt (email, biên bản) như một nguồn.

**Phiên bản:** 1.3.0 (`VERSION`) · **Giấy phép:** giữ mọi quyền (không cấp giấy phép mã nguồn mở) · **Thay đổi:** [CHANGELOG.md](CHANGELOG.md) · **Release notes:** [RELEASE_NOTES.md](RELEASE_NOTES.md)
· **English:** [README.md](README.md) · **Ghi công:** [CREDITS.md](CREDITS.md)

> **Bạn là BA?** Đọc hướng dẫn sử dụng: [core/README.vi.md](core/README.vi.md)
> ([English](core/README.md)). File này được cài vào mọi dự án ở `.ba/core/README.vi.md`.

## Bạn nhận được gì

| | |
|---|---|
| **Trọn vòng đời** | Định nghĩa (start, intake, elicit, scope, model, stories, UX, spec, review, handoff) → Giao hàng (refinement, test & UAT, phát hành) → yêu cầu thay đổi bất cứ lúc nào |
| **Tài liệu chính thức** | `/ba-docs`: BRD, URD, tài liệu User Story (tiếng Việt, Anh hoặc Nhật, có sơ đồ use case, activity, sequence) và hướng dẫn sử dụng cho người dùng cuối, sinh từ artifact, có dẫn nguồn và nhãn bằng chứng, mỗi tài liệu có phê duyệt riêng; hướng dẫn sử dụng chỉ mô tả những gì đã qua test |
| **Tìm hiểu hệ thống cũ** | `/ba-discover`: kho kiến thức có nguồn cho từng hệ thống (các phần và ai nắm gì, quy trình và quy tắc đang chạy, dữ liệu, thuật ngữ, câu hỏi mở) kèm bản tóm tắt cho BA mới; các feature dẫn lại trang đã được xác nhận |
| **Nói bằng lời, không cần nhớ lệnh** | Yêu cầu bằng tiếng Việt hay tiếng Anh được chuyển tới đúng stage (`reference/routing.md`); câu mơ hồ thì AI hỏi lại một câu; mỗi stage kết thúc bằng bước tiếp theo |
| **Hai cách dùng** | **Pipeline** đầy đủ cho một feature, hoặc **ad-hoc**: dùng lẻ một trong 12 skill (intake, elicit, scope, model, stories, UX, spec, review, docs, thiết kế test UAT, handoff, discover) trên nội dung bạn dán hoặc đính kèm, ra bản nháp có đánh dấu trong `adhoc/` — không cần feature, không theo thứ tự stage, không có cổng. Quy tắc nội dung vẫn giữ. `.ba/config.json` → `usage` quyết định khi yêu cầu không nói rõ (mặc định: hỏi một câu) |
| **Ba chế độ** | *quick* cho sửa lỗi và thay đổi nhỏ, *standard*, *controlled* cho dự án có quy định pháp lý hoặc do vendor làm |
| **Cổng do con người đóng** | Phạm vi, review, bàn giao, Definition of Ready, nghiệm thu và phát hành cần đúng người duyệt của cổng đó (họ tên đầy đủ, tên gọi không trùng ai, hoặc mã `STK-`; hiểu được tên tiếng Việt, kính ngữ và tên gõ không dấu) và quyết định có ngày của chính người đó trong lần chạy này; chỉ PO hoặc business owner được đổi chế độ, sửa ô một mình không có tác dụng; `ba check` báo FAIL khi bảng *Gates* lệch với log hoặc không đọc được; ở chế độ controlled, người duyệt tự xác nhận bằng `ba approve` trong terminal của hệ điều hành |
| **Rào cản cho AI** | Nhãn bằng chứng (fact / assumption / inference / unknown); AI không bao giờ tự đặt ưu tiên, ước lượng, mức độ lỗi, kết quả test hay quyết định nghiệm thu; bản nháp vẫn là nháp cho tới khi có người duyệt |
| **Săn khoảng trống** | 12 lăng kính tìm khoảng trống, câu hỏi theo profile, câu hỏi có phương án và khuyến nghị, chia theo stakeholder; trả lời qua chat hoặc phiếu |
| **Thích ứng theo loại công việc** | Profile cho web, mobile, API, tích hợp, batch, dữ liệu, AI, thay đổi nhỏ, quy trình phê duyệt, SaaS, chuyển đổi dữ liệu, và profile của riêng bạn |
| **Review độc lập** | Reviewer ở context mới; mỗi lỗi có bằng chứng; kết luận dựa trên lỗi, không dựa vào một con số; walkthrough với Dev + QA trước khi bàn giao |
| **RTM sống** | `ba rtm` giữ mỗi tiêu chí chấp nhận một dòng với test, kết quả, bằng chứng và người ghi; kết quả thiếu bằng chứng làm kiểm tra thất bại; AC thay đổi thì test lại, lịch sử được giữ |
| **Kiểm tra tự động** | `ba check`: ID, nguồn gốc, Gherkin, từ mơ hồ (tiếng Anh và tiếng Việt), câu hỏi mở, governance, RTM, bàn giao, audit — trong vài giây |
| **Audit trail chống sửa đổi** | Log chuỗi hash ghi quyết định, phê duyệt, cổng và thay đổi file, kèm người phê duyệt, người nhập và model AI |
| **Cho stakeholder** | `ba status` (lời thường, tiếng Anh hoặc tiếng Việt), dashboard HTML, xuất Excel, KPI, và **bản Word** của BRD, URD, tài liệu User Story, hướng dẫn sử dụng (`ba export --doc`) với trang bìa ghi trạng thái duyệt theo log, đổ vào template Word của công ty, có vẽ sơ đồ PlantUML; dùng pandoc nếu máy đã cài |
| **Mọi công cụ AI** | Claude Code, GitHub Copilot, Cursor, Gemini CLI, Kiro (dạng steering hoặc **Kiro Power**), và mọi công cụ đọc `AGENTS.md` (Codex và các công cụ khác) |

## Cài đặt vào dự án

Cần Python 3.9+ (chỉ dùng thư viện chuẩn).

```bash
git clone --branch v1.0.0 https://github.com/Jessie1704/ba-pipeline.git ba-pipeline
python ba-pipeline/install.py init   --target <dự-án> --tools claude,agents-md --model <model AI>   # hoặc: all
python ba-pipeline/install.py update --target <dự-án>      # sau này, khi có bản mới
python ba-pipeline/install.py status --target <dự-án>
```

- **init** chép `core/`, `tools/` và `VERSION` vào `<dự-án>/.ba/`, tạo `.ba/local/` cho template, profile và
  checklist riêng, ghi `.ba/config.json`, và sinh các file mà công cụ AI của bạn đọc.
- **update** hiện changelog kể từ phiên bản của bạn, thay `core/` và `tools/`, giữ `.ba/local/` và cấu hình, nâng
  cấp `_status.md` của mọi feature (mỗi lần nâng cấp được ghi vào audit trail), từ chối hạ phiên bản trừ khi có
  `--force`. **Dự án đang dùng BA Copilot (0.x) nâng cấp tại chỗ.**
- `--dry-run` để xem trước init và update. Mở **phiên mới** trong công cụ AI sau khi cài.

Sau đó mở dự án trong công cụ AI và nói *"bắt đầu một feature mới"* (hoặc `/ba-start`).

## Kiro: dùng dạng Kiro Power (không cần cài)

Repo có sẵn một **Kiro Power** tự chứa trong [`kiro-power/`](kiro-power/) (định dạng Agent Plugins: `plugin.json`, 23 skill,
kèm `POWER.md` cho định dạng power cũ của Kiro). Quy trình chạy từ thư mục `package/` của power; dự án chỉ chứa dữ liệu.

1. Trong Kiro: bảng **Powers** → **Add Custom Power** → **Import power from GitHub** →
   `https://github.com/Jessie1704/ba-pipeline/tree/main/kiro-power`
   (hoặc clone repo rồi dùng **Import power from a folder** → `kiro-power/`).
2. Mở dự án, mở chat thường (Vibe) — không dùng chế độ Spec — và mô tả việc cần làm bằng tiếng Việt hay tiếng Anh
   (*"bắt đầu feature mới: …"*, *"đây là ghi chú họp"*), hoặc gọi skill: `/ba-start`, `/ba-intake`, …
   Máy cần có Python 3.9+; Kiro sẽ hỏi trước khi chạy lệnh.
3. Lệnh đầu tiên AI chạy sẽ tìm thư mục package của power và lưu đường dẫn vào `.ba/config.json` (`ba where --save`),
   để các phiên sau tìm thấy ngay.
4. Tuỳ chọn: *"cài cố định BA Pipeline vào dự án"* (skill **ba-setup**) để chép quy trình vào `.ba/`, giữ một phiên
   bản cố định cho dự án và thêm file cho các công cụ AI khác.

**Cập nhật:** Powers → BA Pipeline → *Check for updates* → *Install updates*. Khi cập nhật, Kiro chạy pull trên bản sao
repo của nó (`~/.kiro/powers/repos/…`), và bước này cần tên tác giả git mà bản sao của Kiro không có; mỗi lần cập nhật
Kiro lại clone mới, cũng không có tên. Từ bản 1.2.1, mỗi khi bạn dùng power (`ba where`, `ba context`, `ba adhoc`),
power tự đặt một tên trung tính cho đúng bản sao đó — không đụng cấu hình git của bạn. Nếu *Check for updates* không
chạy ngay sau khi vừa cài (log *Output* → *Kiro - Powers* báo *"No name was provided for author"*), hãy dùng power
trong một phiên chat trước, hoặc chạy lệnh:

```powershell
git -C "$env:USERPROFILE\.kiro\powers\repos\kiro-power" config user.name "Kiro power updater"; git -C "$env:USERPROFILE\.kiro\powers\repos\kiro-power" config user.email "kiro-power-updater@localhost"
```

```bash
git -C ~/.kiro/powers/repos/kiro-power config user.name "Kiro power updater" && git -C ~/.kiro/powers/repos/kiro-power config user.email "kiro-power-updater@localhost"
```

Khi sửa package, dựng lại power bằng `python tools/build_power.py` (có test báo lỗi nếu power trong repo bị cũ).

## Công cụ dòng lệnh

```bash
python .ba/tools/ba.py check <feature> [--only status,ids,ranges,register,ground,gherkin,tables,ambiguity,open,governance,rtm,handoff,docs,gates,audit]
python .ba/tools/ba.py check --file <đường-dẫn>          # kiểm tra một file lẻ, ví dụ bản nháp ad-hoc
python .ba/tools/ba.py adhoc [<skill> --topic "<chủ đề>"] # cài đặt ad-hoc; file cho bản nháp (hoặc lý do skill chỉ chạy trong pipeline)
python .ba/tools/ba.py turn <feature> [--events <file|->] [--gate --stage "<n Name>"]   # mỗi lượt một lần: sự kiện, số liệu, file thay đổi
python .ba/tools/ba.py context <feature> <stage>         # stage cần gì (kể cả chế độ, cổng con người, RTM)
python .ba/tools/ba.py rtm <feature>                     # tạo/cập nhật rtm.md, ma trận truy vết sống
python .ba/tools/ba.py kpi <feature> [--json]            # KPI phát hành từ RTM và audit log
python .ba/tools/ba.py status <feature> [--html FILE] [--lang en|vi]   # trạng thái bằng lời thường / dashboard một trang
python .ba/tools/ba.py export <feature> [--out FILE.xlsx]               # xuất Excel: register, quyết định, cổng, AC, spec, RTM
python .ba/tools/ba.py export <feature> --doc brd|urd|user-guide | --docs [--reference house.docx] [--engine auto|builtin|pandoc]
                                                         # xuất tài liệu ra Word (exports/<feature>-<doc>-v<phiên-bản>.docx)
python .ba/tools/ba.py export --file <đường-dẫn>         # xuất một file markdown bất kỳ (vd. bản nháp ad-hoc) ra Word
python .ba/tools/ba.py approve <feature> --gate "8 Review" | --doc docs/brd.md | --mode quick --as "<họ tên>" --decision D-NN
                                                         # người duyệt tự xác nhận, trong terminal của chính họ
python .ba/tools/ba.py where [--save]                    # dự án đang dùng bản quy trình nào (bản cài cố định hay bản của power)
python .ba/tools/ba.py discover <hệ-thống>               # tạo hoặc xem kho kiến thức knowledge/<hệ-thống>/
python .ba/tools/ba.py project-context [--init | --stage <stage>]   # context/: dữ kiện chung cho mọi feature
python .ba/tools/ba.py help ["<việc muốn làm>"]          # muốn làm việc này thì dùng lệnh nào
python .ba/tools/ba.py answers new|read <feature> …      # phiếu trả lời cho stakeholder
python .ba/tools/ba.py questions archive <feature>       # chuyển câu hỏi đã đóng sang 02-closed.md
python .ba/tools/ba.py audit event|sync|verify|hook …    # audit trail
```

Cài đặt trong `.ba/config.json`:

- `requirements_dir`, `tools`.
- `usage` (`ask` · `pipeline` · `adhoc`): cách xử lý yêu cầu không nêu feature. Mặc định `ask`.
- `allow_adhoc`: `false` để tắt ad-hoc. Do PO hoặc business owner quyết.
- `adhoc_dir`: thư mục bản nháp ad-hoc. Mặc định `adhoc`.
- `model` (tuỳ chọn): ghi vào mọi sự kiện. Đặt bằng `install.py --model`.
- `human_gates`: cổng con người theo chế độ, ví dụ `{"standard": [3, 8, 9, 11]}`.
- `knowledge_max_age_days`: mặc định 180.

Biến môi trường: `BA_ROOT`, `BA_ACTOR`, `BA_MODEL`, `BA_VIA`, `BA_SESSION`.

## Cấu trúc thư mục

```
core/                         quy trình — cài vào .ba/core/, bị thay khi cập nhật
  README.md, README.vi.md     hướng dẫn sử dụng cho BA (tiếng Anh, tiếng Việt)
  MANUAL.md                   quy tắc AI tuân theo (§0 ánh xạ thuật ngữ sang từng công cụ; §4a rào cản cho AI)
  stages/ba-*.md              20 playbook (13 stage + docs, discover, change, next, step, profile, audit)
  agents/requirements-reviewer.md
  reference/                  ID, audit, kiểm tra, định tuyến (ví dụ tiếng Anh và tiếng Việt)
  templates/                  template theo stage; docs/ (BRD, URD, hướng dẫn sử dụng); knowledge/ (kho kiến thức hệ thống)
  checklists/ profiles/ glossary.md
tools/ba.py                   kiểm tra, RTM, KPI, trạng thái, xuất file, audit trail
tools/adapters.py             file riêng cho từng công cụ (Claude Code, AGENTS.md, Copilot, Cursor, Gemini, Kiro)
tools/build_power.py          dựng kiro-power/ (Kiro Power) từ package
kiro-power/                   Kiro Power: plugin.json, POWER.md, skills/ (22, playbook nằm sẵn bên trong), package/ (quy trình)
install.py                    init · update · status (ghim phiên bản, override, migration)
adapters/CAPABILITIES.md      mỗi công cụ nhận gì; độ tin cậy của định dạng; cách hạ cấp an toàn
examples/requirements/expense-claims/   pilot hư cấu, dùng làm test fixture
tests/                        239 test
```

## Phát triển

```bash
python -m unittest discover -s tests -v
```

Test chạy trên bản sao tạm của `examples/`. Giữ `ba check` của ví dụ không có FAIL. Nếu cố ý đổi một quy tắc, sửa
ví dụ và test cùng lúc. Giữ line ending LF (`.gitattributes` đặt `-text`; `core.autocrlf` phải tắt) để audit log
chuỗi hash của ví dụ vẫn verify được sau khi clone.

## Tình trạng và giới hạn

Quy trình đã được chạy thử trên một feature hư cấu với câu trả lời stakeholder giả lập, chưa chạy với stakeholder
thật và team giao hàng thật; các stage giao hàng (refinement, UAT, phát hành) đã có test cho
phần công cụ nhưng chưa có kinh nghiệm thực tế. Ba vòng review độc lập đã được xử lý trước bản phát hành này. Xem
*Known limitations* trong [RELEASE_NOTES.md](RELEASE_NOTES.md).
