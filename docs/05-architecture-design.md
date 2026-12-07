# 5. Architecture Design
> **Owner:** TV3 – Nguyễn Anh Quân (`2412900`) *(3 points — Expected length: 1 page)*

## 5.1 Selected Architectural Pattern
- **Architectural Pattern:** **Layered Architecture (4-Layer Pattern)** — Presentation, Business Logic (Service), Data Access, and Infrastructure & External Services.

## 5.2 High-Level Architecture Diagram
![Fig. 5.1 – SERS 4-Layer Architecture Diagram](../diagrams/Architecture%20Diagram.drawio.png)

*Figure 5.1: High-level 4-Layer Architecture of SERS illustrating external actors, layer boundaries, service interactions, repository abstractions, and external notification channels.*

## 5.3 Role of Each Layer and Component

| Layer | Main Components | Role | Related Requirements |
| :--- | :--- | :--- | :--- |
| **1. Presentation** | Web UI, REST API Controller, Auth Middleware | Provides a clean web interface where users can add an event and reminder in 3 steps or fewer with clear error messages. Enforces HTTPS, validates login sessions, and blocks non-admins from admin endpoints. | FR1, FR5, FR10, NFR3, NFR4 |
| **2. Business Logic (Service)** | Account / Admin Service, `EventService`, `ReminderScheduler`, `NotificationService` | Executes core domain rules: validates input (`validate()`), enforces event ownership on edits/deletes, manages event lifecycle (`CREATED → SCHEDULED → NOTIFIED → COMPLETED / CANCELLED`), shares events (`shareEvent()`), polls due reminders (`checkDueReminders()`), and dispatches notifications (`sendReminder()`). | FR1–FR10, NFR1, NFR2, NFR3, NFR5 |
| **3. Data Access** | `EventRepository`, User & Invitation Repository, `ReminderRepository` | Encapsulates persistence operations (`save()`, `delete()`, `findById()`, `getEvents()`), decoupling business logic from storage (relational database or in-memory mock store). | FR2–FR5, NFR1, NFR5 |
| **4. Infrastructure & External Services** | Relational DB / Mock Store, `EmailChannel`, `PushChannel` | Stores application data and hashed passwords securely, and integrates with external email/push providers to deliver reminders. | FR7, NFR2, NFR3 |

## 5.4 Data Flow Between Layers
1. **Creating an Event and Setting a Reminder (FR2, FR6, US1):** The user submits the event form (with an optional `remindBefore` offset) over HTTPS. The API Controller verifies the session and calls `EventService.createEvent()`. `EventService` runs `validate()` to confirm a non-empty title and future start time, then persists the event as `CREATED` via `EventRepository.save()`. If a reminder is requested, it calls `ReminderScheduler.scheduleReminder()` to store the reminder and transition the event to `SCHEDULED`, returning a confirmation to the UI.
2. **Editing, Cancelling, and Deleting an Event (FR3, FR4, FR8, US2, US3, US6):** Before modifying or removing an event, `EventService` verifies ownership (`NFR3`). Updating start time or `remindBefore` reschedules the reminder via `ReminderScheduler`. Deleting or cancelling (`Event.cancel()`) deactivates pending reminders so no stale alerts are sent.
3. **Sending Reminders Automatically (FR7, FR8, US5):** In the background, `ReminderScheduler` periodically runs `checkDueReminders()` to fetch due reminders for `SCHEDULED` events from `ReminderRepository`. For each due reminder, it invokes `NotificationService.sendReminder()`, which delivers the alert via `EmailChannel` or `PushChannel`, marks the reminder sent, and updates the event via `Event.markNotified()`.

## 5.5 Why This Architecture Fits SERS
- **Testable and Maintainable (NFR5):** Separating `EventService` from `EventRepository` enforces single responsibility and allows swapping the database for in-memory mock stores during unit testing (enabling ≥ 70% service-layer coverage).
- **Responsive and Timely (NFR1, NFR2):** Running `ReminderScheduler` asynchronously prevents email/push latency from blocking user CRUD requests (keeping API responses ≤ 2 s) while ensuring reminders arrive within ±60 s of trigger time.
- **Secure and Extensible (NFR3, MoSCoW):** HTTPS and authentication live in Presentation, ownership checks live in Service, and pluggable `NotificationChannel` interfaces allow adding SMS or calendar sync later without modifying core event logic.
- **Right-Sized for Project Scope:** Avoids unnecessary distributed overhead (such as microservices) while mapping 1-to-1 with the UML packages in Section 4.

## 5.6 Suggested Technology Stack *(Optional)*
| Layer | Suggested Tool | Rationale |
| :--- | :--- | :--- |
| **Presentation (Frontend)** | React (or HTML/CSS/JS) | Builds a clean single-page event form in ≤ 3 steps (NFR4). |
| **Business Logic & Scheduler** | Python (Flask) + APScheduler | Readable, modular code (`services/`, `repositories/`) matching the sample implementation in Section 6. |
| **Security & Testing** | HTTPS, `bcrypt`, `pytest` | Secure password hashing (NFR3) and fast automated unit/coverage testing (NFR5). |
| **Data Access & Storage** | SQLAlchemy + SQLite (or Mock Store) | Zero-setup storage for concept scope; easily portable to PostgreSQL. |
| **External Channels** | SMTP (`smtplib`) / FCM | Standard interfaces for `EmailChannel` and `PushChannel`. |
