# Sơ đồ (Diagrams)

Thư mục này chứa ảnh xuất (PNG) của các sơ đồ UML trong Mục 4 – System Modeling (TV2). Các sơ đồ được vẽ bằng Visual Paradigm và đã được đối chiếu với code mẫu trong `src/sers/` (TV4).

| File | Hình | Nội dung |
|---|---|---|
| `Sequence diagram.png` | Fig. 4.1 | Luồng tạo sự kiện (kèm nhắc nhở tùy chọn) |
| `State machine diagram.png` | Fig. 4.2 | Vòng đời của một `Event` |
| `Class diagram.png` | Fig. 4.3 | Các lớp, chia theo 3 package Domain / Service / Repository |

Các sơ đồ khác cũng đặt trong thư mục này khi hoàn thành: burndown chart (Leader – Mục 3) và architecture diagram (TV3 – Mục 5).

## Quy ước chung

- Tên lớp và phương thức trên sơ đồ viết theo camelCase (ví dụ `scheduleReminder`). Code Python dùng tên snake_case tương ứng theo PEP 8 (ví dụ `schedule_reminder`).
- `ReminderScheduler.scheduleReminder` nhận cả đối tượng `Event`, không nhận `eventId`. Lý do: scheduler cần `startTime` để tính giờ nhắc và cần gọi `Event.schedule()`, nên nhận đối tượng thì không phải tra lại repository.
- Tham số khoảng nhắc trước có tên `minutes` (số phút). Trên sequence diagram, giá trị truyền vào là `remindBefore` lấy từ form.

## Fig. 4.1 – Sequence diagram: Tạo sự kiện

Mô tả luồng US1 / FR2 / FR6: người dùng tạo sự kiện và có thể đặt nhắc nhở.

- **Lifeline:** User, Event UI, Event Service, Reminder Scheduler, Event Repository, Reminder Repository. Hai đối tượng `Event` và `Reminder` được tạo trong luồng (`<<create>>`).
- **Luồng chính:**
  1. User mở form và gửi `submitEvent(...)`.
  2. Event UI gọi `createEvent(userId, eventDTO)`.
  3. Event Service tự kiểm tra bằng `validate(eventDTO)`.
- **Khung `alt` – dữ liệu hợp lệ:**
  1. Tạo `Event`, gọi `save(event)` và nhận về `eventId`.
  2. Nếu có `remindBefore`, khung `opt` chạy `scheduleReminder(event, remindBefore)`. Bên trong khung, Reminder Scheduler lần lượt:
     - tạo `Reminder`
     - gọi `save(reminder)`
     - gọi `Event.schedule()`
     - gọi `save(event)`
     - trả `reminder` về Event Service
  3. UI hiển thị thành công.
- **Khung `alt` – dữ liệu không hợp lệ** (tiêu đề rỗng hoặc ngày đã qua): trả về `validationError(messages)`, UI hiển thị lỗi và không lưu gì.

## Fig. 4.2 – State machine diagram: Vòng đời Event

Mô tả các trạng thái của `EventStatus` (FR8), khớp với các phương thức chuyển trạng thái trong `Event`.

- **Created:** trạng thái sau `createEvent(userId, dto)` khi dữ liệu hợp lệ.
- **Active** (trạng thái phức hợp) gồm:
  - **Scheduled:** vào từ Created qua `scheduleReminder(event, minutes) [triggerTime > now] / schedule()`. Self-loop `updateEvent(dto) / scheduleReminder(event, minutes)` cho phép lên lịch lại.
  - **Notified:** vào khi `reminderDue [now >= triggerTime] / sendReminder(r, e)`. Nếu gửi thất bại, sự kiện vẫn ở Scheduled và được thử lại ở lần kiểm tra sau.
- **Completed:** từ Notified khi `eventEnded [now >= endTime]`. Code mẫu chưa có thành phần tự động gọi chuyển trạng thái này.
- **Cancelled:** `cancel()` được phép từ Created và từ mọi trạng thái trong Active (US6).
- Completed và Cancelled là trạng thái kết thúc.

## Fig. 4.3 – Class diagram

Các lớp được chia theo 3 package, tương ứng các tầng trong kiến trúc (Mục 5).

- **Domain:**
  - `Account` (trừu tượng), với hai lớp con `User` và `Admin`.
  - `Event` có `Location` (0..1), `Invitation` (0..*) và `Reminder` (0..*).
  - Hai enum `EventStatus` và `InvitationStatus`.
- **Service:**
  - `EventService`: tạo, sửa, xóa, hủy và chia sẻ sự kiện. `deleteEvent` và `cancelEvent` nhận `userId` để kiểm tra quyền sở hữu (NFR3).
  - `ReminderScheduler`: `scheduleReminder(event, minutes)`, `checkDueReminders(now)` và `cancelReminders(eventId)`.
  - `NotificationService`: `sendReminder(r, e)` gửi nhắc nhở qua một hoặc nhiều `NotificationChannel` (`EmailChannel`, `PushChannel`).
- **Repository:** hai interface `EventRepository` và `ReminderRepository`.
- **Phụ thuộc giữa các tầng:**
  - `EventService` ⇢ `EventRepository` (persists)
  - `ReminderScheduler` ⇢ `EventRepository` và `ReminderRepository`
  - `NotificationService` ⇢ `EventRepository` (saves NOTIFIED, tức lưu trạng thái đã thông báo sau khi gửi thành công)
