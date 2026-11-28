# 4. System Modeling
> **Owner:** TV2 *(4 points — 2–3 UML diagrams with short captions)*

> Note: Keep class, attribute, and method names consistent with **TV1** (Requirements), **TV3** (Architecture), and **TV4** (Code). Export high-resolution images to `../diagrams/`.

## 4.1 Sequence Diagram (e.g., User Creates a New Event)
```mermaid
sequenceDiagram
    actor User
    participant UI as EventUI
    participant Ctrl as EventController
    participant Repo as EventRepository
    User->>UI: Enter event details & click Save
    UI->>Ctrl: createEvent(title, date, time, location)
    Ctrl->>Repo: save(event)
    Repo-->>Ctrl: success
    Ctrl-->>UI: Display confirmation message
```
*Caption: ...*

## 4.2 State Diagram (Event Lifecycle)
> Lifecycle: `Created → Scheduled → Notified → Completed / Cancelled`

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
*Caption: ...*

## 4.3 Class Diagram (Main Entities & Methods)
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
*Caption: ...*
