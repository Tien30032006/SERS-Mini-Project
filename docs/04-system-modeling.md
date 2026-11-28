# 4. System Modeling
> **Phụ trách:** TV2 *(4 điểm — 2–3 sơ đồ UML kèm chú thích ngắn)*

> Lưu ý: Thống nhất tên lớp/hàm với **TV1** (Requirements), **TV3** (Architecture) và **TV4** (Code). Có thể vẽ bằng Mermaid/PlantUML/Draw.io và xuất ảnh vào thư mục `../diagrams/`.

## 4.1 Sequence Diagram (Ví dụ: User tạo sự kiện mới)
```mermaid
sequenceDiagram
    actor User
    participant UI as EventUI
    participant Ctrl as EventController
    participant Repo as EventRepository
    User->>UI: Nhập thông tin sự kiện & nhấn Save
    UI->>Ctrl: createEvent(title, date, time, location)
    Ctrl->>Repo: save(event)
    Repo-->>Ctrl: success
    Ctrl-->>UI: Hiển thị thông báo tạo thành công
```
*Chú thích: ...*

## 4.2 State Diagram (Vòng đời sự kiện)
> Theo đề bài: `Created → Scheduled → Notified → Completed / Cancelled`

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Scheduled : setReminder()
    Scheduled --> Notified : triggerReminder()
    Notified --> Completed : eventEnded()
    Created --> Cancelled : cancelEvent()
    Scheduled --> Cancelled : cancelEvent()
    Completed --> [*]
    Cancelled --> [*]
```
*Chú thích: ...*

## 4.3 Class Diagram (Các thực thể chính & phương thức)
```mermaid
classDiagram
    class User {
        +String userId
        +String name
        +String email
        +createEvent()
    }
    class Event {
        +String eventId
        +String title
        +DateTime startTime
        +String status
        +updateDetails()
        +cancel()
    }
    class Reminder {
        +String reminderId
        +DateTime remindAt
        +send()
    }
    User "1" --> "*" Event : owns
    Event "1" --> "0..*" Reminder : has
```
*Chú thích: ...*
