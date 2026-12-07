# 4. System Modeling
> **Owner:** TV2 – Lương Hoàng Vĩnh Tiến (`2413477`) *(4 points — 3 UML diagrams with short captions)*

All three UML diagrams were authored in Visual Paradigm and cross-checked against Section 2 (`FR1–FR10`, `US1–US8`), Section 5 (Layered Architecture), and Section 6 (`src/sers/`).

### Naming & Design Conventions
- **Identifier style:** UML diagrams use `camelCase` (e.g., `scheduleReminder`, `checkDueReminders`), while the Python implementation in `src/sers/` uses equivalent PEP 8 `snake_case` names (`schedule_reminder`, `check_due_reminders`).
- **Passing `Event` to `ReminderScheduler`:** `scheduleReminder(event: Event, minutes: int)` takes the `Event` object directly (rather than `eventId`) because the scheduler needs `event.startTime` to compute the trigger timestamp and invokes `event.schedule()` without an extra repository lookup.

---

## 4.1 Sequence Diagram — Create Event with Optional Reminder
![Fig. 4.1 – Sequence Diagram: Create Event](../diagrams/Sequence%20diagram.png)

*Figure 4.1: Sequence diagram for `US1 / FR2 / FR6`. When a user submits the event form, `EventService` validates the `EventDTO`. Under the valid `alt` branch, it creates and saves the `Event`, and if `remindBefore != null` (`opt` block), delegates to `ReminderScheduler` to create/save the `Reminder`, transition the event via `schedule()`, and persist the updated `Event`. Under the invalid `alt` branch (empty title or past date), a validation error is returned and nothing is persisted.*

---

## 4.2 State Machine Diagram — Event Lifecycle
![Fig. 4.2 – State Machine Diagram: Event Lifecycle](../diagrams/State%20machine%20diagram.png)

*Figure 4.2: State machine diagram for `EventStatus` (`FR8`, `US5`, `US6`). A valid event starts in `CREATED` and enters the composite `Active` state (`SCHEDULED`) when a reminder is scheduled. Editing a scheduled event triggers a self-transition to reschedule its reminder. When `now >= triggerTime`, `sendReminder(r, e)` transitions the event to `NOTIFIED` (on delivery failure it stays `SCHEDULED` for retry on the next tick). Once `now >= endTime`, it reaches `COMPLETED`. Calling `cancel()` is allowed from `CREATED` or any state inside `Active`, transitioning to `CANCELLED`.*

---

## 4.3 Class Diagram — Main Entities, Services & Repositories
![Fig. 4.3 – Class Diagram: SERS](../diagrams/Class%20diagram.png)

*Figure 4.3: Class diagram organized into three packages matching the Layered Architecture: **Domain** (`Account`, `User`, `Admin`, `Event`, `Location`, `Invitation`, `Reminder`, `EventStatus`, `InvitationStatus`), **Service** (`EventService`, `ReminderScheduler`, `NotificationService`, `NotificationChannel`, `EmailChannel`, `PushChannel`), and **Repository** (`EventRepository`, `ReminderRepository`). Ownership checks (`userId` on `deleteEvent`/`cancelEvent`) enforce `NFR3`, and `NotificationService` persists the `NOTIFIED` status via `EventRepository` after successful delivery.*
