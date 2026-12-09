# Tài liệu yêu cầu người dùng (URD) — <Tên tính năng hoặc dự án>

> Tạo bởi `/ba-docs urd --lang vi`: hệ thống phải làm gì, nhìn từ phía người dùng cuối, theo từng use case.
> Mỗi nội dung ghi ID nguồn hoặc nhãn — **[Fact]** · **[Assumption]** · **[Inference]** · **[Unknown]** (một `Q-`
> có người trả lời). Không tự đặt persona, SLA, khối lượng hay chỉ tiêu: thiếu thì ghi thành câu hỏi.
> Các bản ngôn ngữ: `urd.md` (English) · `urd.vi.md` (Tiếng Việt) · `urd.ja.md` (日本語) — cùng mục, cùng thứ tự.
> Sơ đồ viết bằng khối PlantUML (```plantuml): `ba export` vẽ thành hình trong bản Word. Giữ nguyên cột đầu của bảng
> *Thông tin tài liệu* (công cụ kiểm tra đọc các dòng *Document*, *Version*, *Review status*).

## Thông tin tài liệu
| Item | Detail |
|------|--------|
| Document | URD-<slug> |
| Version | 0.1 |
| Review status | Draft · In review · Approved |
| BA (người soạn) | |
| Đại diện người dùng (review) | |
| Product Owner (phê duyệt) | |
| Lập từ | `03-scope.md` · `04-model.md` · `05-stories.md` · `06-ux.md` · `07-spec.md` (ngày) |

## 1. Giới thiệu

### 1.1 Tổng quan
<Tài liệu này đặc tả gì, cho hệ thống nào, nhóm người dùng nào. Nguồn: `03-scope.md`.>

### 1.2 Hiện trạng
<Hiện nay công việc được làm thế nào và vướng ở đâu, lấy từ luồng as-is trong `04-model.md` và mô tả vấn đề trong
`03-scope.md`. Chỉ ghi sự kiện có nguồn.>

### 1.3 Yêu cầu
<Thay đổi phải đạt được gì: các mục tiêu `G-` trong `03-scope.md`, diễn đạt theo cách người dùng hiểu.>

### 1.4 Thuật ngữ và từ viết tắt
Lấy từ bảng thuật ngữ trong `04-model.md` và `glossary.md`.
| Thuật ngữ | Mô tả |
|-----------|-------|

### 1.5 Tài liệu tham khảo
Lấy từ danh mục nguồn (`SRC-`).
| Tên tài liệu | Thời gian ban hành | Nguồn | Ghi chú |
|--------------|--------------------|-------|---------|

## 2. Tổng quan về hệ thống phần mềm

### 2.1 Sơ đồ use case
Đủ mọi actor trong `04-model.md` → vai trò, mọi use case của mục 3, ranh giới hệ thống; chỉ dùng `<<include>>` /
`<<extend>>` khi luồng nghiệp vụ nói vậy.

```plantuml
@startuml
left to right direction
actor "<Actor 1>" as A1
actor "<Hệ thống ngoài>" as S1 <<system>>
rectangle "<Tên hệ thống>" {
  usecase "<Use case 1>" as UC1
  usecase "<Use case 2>" as UC2
}
A1 --> UC1
A1 --> UC2
UC1 --> S1
UC2 .> UC1 : <<include>>
@enduml
```

### 2.2 Danh sách chức năng
Mỗi use case một dòng. *Cách tìm ra UC*: business flow, danh mục đầu vào, workshop… (ghi `SRC-`).
| Actor | Ứng dụng / màn hình | Chức năng (UC-) | Mô tả ý nghĩa | Độ ưu tiên | Cách tìm ra UC | Stories |
|-------|---------------------|-----------------|---------------|------------|----------------|---------|

## 3. Yêu cầu tính năng
Mỗi use case một mục (các luồng chính trong `04-model.md` cùng các story của nó). Use case nào cũng có ít nhất một
luồng ngoại lệ.

### 3.1 Chức năng "<tên>" (UC-01)

#### 3.1.1 Đặc tả use case
| Item | Detail |
|------|--------|
| Use case name | |
| Use case ID | UC-01 |
| Use case description | |
| Actor | <vai trò, và các hệ thống tham gia> |
| Priority | High · Medium · Low |
| Trigger | |
| Pre-condition | |
| Post-condition | |
| Basic flow | B1: … B2: … (mỗi bước: người dùng làm gì → hệ thống phản hồi gì; ghi `SCR-` nếu có màn hình) |
| Exception flow | <từ các AC trường hợp lỗi, kèm nguyên văn thông báo `MSG-`> |
| Alternative flow | <từ các AC luồng thay thế> |
| Business rules | BR-… (nguyên văn như `07-spec.md`) |
| Stories / AC | US-…, AC-… |

#### 3.1.2 Luồng sơ đồ (activity diagram)
Mỗi actor hoặc hệ thống một làn (swimlane). Mỗi điểm rẽ nhánh vẽ đủ mọi kết quả, kể cả sai dữ liệu, hết thời gian,
người dùng huỷ.

```plantuml
@startuml
|<Actor>|
start
:<Người dùng thao tác>;
|<Hệ thống>|
:<Hệ thống kiểm tra …>;
if (<Điều kiện>?) then (đúng)
  :<Kết quả>;
else (sai)
  :Hiển thị MSG-01;
  stop
endif
|<Actor>|
:<Thao tác tiếp theo>;
stop
@enduml
```

**Mô tả luồng sơ đồ**
| Bước | Actor | Hành động | Quy tắc / thông báo |
|------|-------|-----------|---------------------|
| B1 | | | |

#### 3.1.3 Sơ đồ tuần tự (sequence diagram)
Chỉ khi use case gọi sang hệ thống khác (một `INT-` trong `07-spec.md`); nếu không thì ghi "không áp dụng".

```plantuml
@startuml
actor "<Actor>" as U
participant "<App>" as APP
participant "<Back end>" as BE
participant "<Hệ thống ngoài>" as EXT
U -> APP : <thao tác>
APP -> BE : <yêu cầu>
BE -> EXT : <gọi API (INT-…)>
EXT --> BE : <kết quả>
alt <thành công>
  BE --> APP : <kết quả>
else <lỗi>
  BE --> APP : <mã lỗi> → MSG-…
end
@enduml
```

## 4. Yêu cầu khác đối với phần mềm
Yêu cầu phi chức năng trong `07-spec.md` (`NFR-`). Mục nào chưa có câu trả lời thì để **[Unknown]** kèm `Q-` và đầu
mối phải trả lời (nghiệp vụ, phát triển CNTT, hạ tầng, bảo mật…).
| # | Hạng mục | Yêu cầu / SLA | Đầu mối trả lời | Nguồn |
|---|----------|---------------|-----------------|-------|
| 1 | Mức độ sẵn sàng của dịch vụ | | Nghiệp vụ | |
| 2 | Đối tượng sử dụng là ai, ngồi ở đâu | | Nghiệp vụ | |
| 3 | Tổng số người dùng sau khi go-live | | Nghiệp vụ | |
| 4 | Số giao dịch / người dùng đồng thời | | Nghiệp vụ | |
| 5 | Mức tăng trưởng giao dịch / người dùng mỗi năm | | Nghiệp vụ | |
| 6 | Thời gian lưu trữ dữ liệu online | | Nghiệp vụ | |
| 7 | Thời gian lưu trữ dữ liệu offline | | Nghiệp vụ | |
| 8 | Có cần DR hay không | | Nghiệp vụ | |
| 8.1 | Thời gian gián đoạn tối đa chấp nhận được (MAO) | | Nghiệp vụ | |
| 8.2 | Điểm khôi phục dữ liệu (RPO): chấp nhận mất dữ liệu đến thời điểm nào | | Nghiệp vụ | |
| 8.3 | Khả năng đáp ứng tối thiểu sau khôi phục (RLO) | | Nghiệp vụ | |
| 9 | Dung lượng dữ liệu khởi tạo cho máy chủ CSDL, ứng dụng | | CNTT | |
| 10 | Mô hình ứng dụng mong muốn | | CNTT | |
| 11 | Nền tảng phần cứng, hệ điều hành, CSDL, middleware | | CNTT | |
| 12 | Cấu hình phần cứng cho ứng dụng | | CNTT | |
| 13 | Cluster / HA / load balancing, ở mức nào | | CNTT | |
| 14 | Băng thông cần cho một giao dịch / kết nối | | CNTT | |
| 15 | Bảo mật, dữ liệu cá nhân, audit | | Bảo mật | |
| 16 | Khả dụng và hỗ trợ tiếp cận | | UX | |

## 5. Tổng hợp và mức độ ưu tiên của các yêu cầu
Độ ưu tiên lấy từ story (Must → Cao, Should → Trung bình, Could → Thấp), dựa trên ràng buộc thời gian và mức ảnh hưởng
tới người dùng.
| Reg # | Yêu cầu | Độ ưu tiên | Mô tả |
|-------|---------|------------|-------|

## 6. Phê duyệt
| Vai trò | Họ tên | Quyết định | Ngày | Bằng chứng |
|---------|--------|------------|------|------------|
| Đại diện người dùng | | Reviewed | | D-… / SRC-… |
| Product Owner | | Approved · Approved with changes · Rejected | | D-… |

## Lịch sử tài liệu
| Phiên bản | Ngày | Thay đổi | Người sửa |
|-----------|------|----------|-----------|
