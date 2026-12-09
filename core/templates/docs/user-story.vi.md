# Tài liệu User Story — <Tên tính năng hoặc dự án>

> Tạo bởi `/ba-docs user-story --lang vi`: quy trình nghiệp vụ và từng user story kèm tiêu chí chấp nhận, dành cho đội
> phát triển, người review phía khách hàng và QA. Mỗi nội dung ghi ID nguồn hoặc nhãn — **[Fact]** ·
> **[Assumption]** · **[Inference]** · **[Unknown]** (một `Q-` có người trả lời). Story và AC chép nguyên từ
> `05-stories.md`, không viết lại.
> Các bản ngôn ngữ: `user-story.md` (English) · `user-story.vi.md` (Tiếng Việt) · `user-story.ja.md` (日本語).
> Sơ đồ viết bằng khối PlantUML (```plantuml): `ba export` vẽ thành hình trong bản Word. Giữ nguyên cột đầu của bảng
> *Thông tin tài liệu* (công cụ kiểm tra đọc các dòng *Document*, *Version*, *Review status*).

## Thông tin tài liệu
| Item | Detail |
|------|--------|
| Document | USD-<slug> |
| Version | 0.1 |
| Review status | Draft · In review · Approved |
| BA (người soạn) | |
| Product Owner (phê duyệt) | |
| Lập từ | `03-scope.md` · `04-model.md` · `05-stories.md` · `06-ux.md` · `07-spec.md` (ngày) |

## I. Phiên bản và phê duyệt

### 1. Ma trận trách nhiệm
R: người soạn tài liệu · A: chịu trách nhiệm về tính chính xác · S: hỗ trợ · C: được tham vấn (cung cấp đầu vào) ·
I: được thông báo mọi thay đổi · \*: được uỷ quyền phê duyệt thay đổi. Lấy từ *Governance* trong `_status.md`.
| Họ tên | Chức danh | * | R | A | S | C | I |
|--------|-----------|---|---|---|---|---|---|

### 2. Lịch sử thay đổi
Mọi phiên bản của tài liệu này.
| Ngày | Phiên bản | Người tạo | Người duyệt | Thay đổi |
|------|-----------|-----------|-------------|----------|

## II. Mục đích, phạm vi và tài liệu tham chiếu

### 1. Mục đích
Tài liệu mô tả yêu cầu nghiệp vụ và yêu cầu chức năng chi tiết của <sản phẩm>. Đây là đầu vào cho các giai đoạn tiếp
theo (thiết kế, phát triển, kiểm thử).

### 2. Tài liệu tham chiếu
Lấy từ danh mục nguồn (`SRC-`).
| Tên tài liệu | Phiên bản | Nguồn |
|--------------|-----------|-------|

### 3. Phạm vi

#### 3.1 Trong phạm vi
Các mục `IS-` trong `03-scope.md`: nền tảng, actor, quy trình nghiệp vụ và tích hợp, tính năng.
| ID | Hạng mục | Mục tiêu |
|----|----------|----------|

#### 3.2 Ngoài phạm vi
Các mục ngoài phạm vi trong `03-scope.md`, kèm lý do.

## III. Thuật ngữ

### 1. Định nghĩa
| Thuật ngữ | Định nghĩa |
|-----------|------------|

### 2. Từ viết tắt
| Viết tắt | Ý nghĩa |
|----------|---------|

## IV. Tổng quan sản phẩm

### 1. Tổng quan sản phẩm
<Sản phẩm là gì, dành cho ai, đáp ứng nhu cầu người dùng và nghiệp vụ nào. Nguồn: `03-scope.md`, `G-`.>

### 2. Actor
Lấy từ `04-model.md` → vai trò.
| Actor | Mô tả | Nhu cầu | Use case / story chính |
|-------|-------|---------|------------------------|

## V. Quy trình nghiệp vụ

### 1. Quy trình nghiệp vụ

#### a. Sơ đồ
Luồng to-be trong `04-model.md`, mỗi vai trò hoặc hệ thống một làn (swimlane).

```plantuml
@startuml
|<Vai trò 1>|
start
:<Công việc 1>;
|<Vai trò 2>|
:<Công việc 2>;
if (<Quyết định>?) then (duyệt)
  :<Công việc 3>;
else (từ chối)
  |<Vai trò 1>|
  :<Công việc 4>;
endif
stop
@enduml
```

#### b. Vai trò và trách nhiệm
| STT | Vai trò | Viết tắt | Mô tả |
|-----|---------|----------|-------|

C: người tạo · R: người review · S: hỗ trợ · A: người duyệt · I: được thông báo.
| STT | Công việc | <Vai trò 1> | <Vai trò 2> | <Vai trò 3> |
|-----|-----------|-------------|-------------|-------------|

#### c. Mô tả chi tiết
| Bước | Tên | Đầu vào | Mô tả | Đầu ra | Người phụ trách |
|------|-----|---------|-------|--------|-----------------|

### 2. Sơ đồ use case

```plantuml
@startuml
left to right direction
actor "<Actor 1>" as A1
rectangle "<Tên hệ thống>" {
  usecase "<Story / use case 1>" as UC1
  usecase "<Story / use case 2>" as UC2
}
A1 --> UC1
A1 --> UC2
@enduml
```

## VI. Tổng quan hệ thống
<Các module và hệ thống tích hợp (`INT-` trong `07-spec.md`); thêm sơ đồ thành phần hoặc sơ đồ tuần tự khi cần.>

## VII. Quy ước chung
Quy tắc áp dụng cho mọi màn hình, lấy từ `07-spec.md` và `06-ux.md`; ghi "không áp dụng" nếu không có giao diện.

### 1. Quy ước thông báo lỗi
### 2. Quy ước xoá
### 3. Quy ước phân trang
### 4. Quy ước tìm kiếm
### 5. Quy ước ngày giờ
### 6. Quy ước nút bấm

## VIII. Đặc tả yêu cầu chức năng

### 1. US-001 · <Tên story>

#### a. Phát biểu user story
| Ai | Cái gì | Tại sao |
|----|--------|---------|
| <vai trò hoặc persona> | <hành động, hành vi, tính năng hoặc chất lượng cần có> | <lợi ích người dùng nhận được → G-NN> |

#### b. Actor và điều kiện dữ liệu
<Ai thực hiện, và dữ liệu nào phải có sẵn hoặc ở trạng thái nào trước khi bắt đầu.>

#### c. Quy tắc nghiệp vụ
| ID | Quy tắc | Thông báo |
|----|---------|-----------|
| BR-… | <nguyên văn như `07-spec.md`> | MSG-… "<nguyên văn>" |

#### d. Luồng xử lý

```plantuml
@startuml
|<Actor>|
start
:<Thao tác>;
|<Hệ thống>|
if (<Kiểm tra>?) then (đúng)
  :<Kết quả>;
else (sai)
  :Hiển thị MSG-…;
endif
stop
@enduml
```

#### e. Tiêu chí chấp nhận
Chép nguyên từ `05-stories.md`. Từ điểm vào tới điểm ra; quá 9 AC thì nên tách story.
```gherkin
# AC-001.1 — điểm vào
Scenario: <tên>
  Given <điều kiện ban đầu>
  When <người dùng thao tác>
  Then <kết quả mong đợi>
```

## Phê duyệt
| Vai trò | Họ tên | Quyết định | Ngày | Bằng chứng |
|---------|--------|------------|------|------------|
| Product Owner | | Approved · Approved with changes · Rejected | | D-… |
