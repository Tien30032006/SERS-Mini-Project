# 1. System Description
> **Owner:** Leader – Huỳnh Tấn Tiến (`2413468`)

## 1.1 Overview
The **Smart Event Reminder System (SERS)** is a lightweight software system designed to help users organize personal and collaborative schedules by managing events and delivering timely reminders before each event begins. The project applies the end-to-end software engineering lifecycle—from requirements engineering and Agile Scrum planning to UML modeling, layered architecture design, clean sample implementation, peer code inspection, automated testing, and team retrospective.

## 1.2 Main Functions
- **Event Management:** Create, edit, view, cancel, and delete events with validation rules (non-empty title, future start time, valid end time).
- **Event Details:** Store structured event metadata including title, description, start/end date and time, and an optional location.
- **Automated Reminders:** Configure reminder offsets (`remindBefore` in minutes) and trigger timely notifications through pluggable delivery channels (`EmailChannel`, `PushChannel`) before events occur.
- **Event Lifecycle Tracking:** Maintain a well-defined state transition lifecycle (`CREATED → SCHEDULED → NOTIFIED → COMPLETED / CANCELLED`) with strict ownership checks.
- **Optional Extensions:** Share events by inviting other users via email (`Invitation` with `PENDING / ACCEPTED / DECLINED` states) and allow administrators to lock accounts or view system summary reports.

## 1.3 Scope & Boundaries
- **Concept-Level System:** No full production UI deployment or external database server is required; the design uses clean in-memory repositories and fake notification channels to demonstrate real executable behavior.
- **Engineering Emphasis:** Priority is placed on requirement traceability, UML consistency across all sections, architectural clarity, code quality (inspection and refactoring), and verifiable unit/integration tests.
- **Out of Scope (Current Release):** Recurring events, third-party calendar synchronization (e.g., Google Calendar), SMS gateways, and file attachments are deferred to future releases.
