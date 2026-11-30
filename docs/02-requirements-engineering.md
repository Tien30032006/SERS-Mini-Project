# 2. Requirements Engineering
> **Owner:** TV1 *(3 points — Expected length: 1–2 pages)*

This section defines **what** SERS must do and **who** it serves. All requirement IDs (FR, NFR, US) are referenced by the UML models (Section 4, Figures 4.1–4.3), the architecture (Section 5) and the test cases (Section 7). Class, method and status names follow the class diagram (`../diagrams/Class diagram.png`) so the report stays consistent end to end.

## 2.1 Stakeholders
| Stakeholder | Role | Needs / Interest | Interaction with SERS |
| :--- | :--- | :--- | :--- |
| **User** | Primary actor; creates and manages events, and receives reminders. | Quick event management, reliable reminders, optional sharing. | Logs in; creates, edits, deletes and views events; sets reminders; sends and answers invitations. |
| **Admin** | Manages user accounts and system data *(optional)*. | Prevent misuse; monitor system usage. | Locks user accounts (`lockUser`); views system reports (`viewSystemReport`). |
| **Notification Service** | Triggers and delivers reminders before events occur. | Receives due reminders and delivers them on time. | `ReminderScheduler` triggers `NotificationService`, which sends through `EmailChannel` / `PushChannel`. |
| **Project Team** | Designers and developers of SERS. | Clear, consistent, testable requirements. | Elicits, models, implements and tests the system. |
| **Instructor** | Evaluates the software engineering process and documentation. | Evidence of a sound process and quality documentation. | Assesses the final report against the rubric. |

## 2.2 Functional Requirements (At least 6 FRs)
| ID | Requirement | Main model elements |
| :--- | :--- | :--- |
| **FR1** | The system shall let a registered user log in and log out securely. | `Account.login()`, `Account.logout()` |
| **FR2** | The system shall let a user create an event with title, description, start/end date-time and an optional location. Input is validated (title not empty, start time not in the past). | `EventService.createEvent()`, `validate()`, `Event`, `Location` |
| **FR3** | The system shall let a user edit the details of an event they own. | `EventService.updateEvent()` |
| **FR4** | The system shall let a user delete an event they own, including its reminders. | `EventService.deleteEvent()` |
| **FR5** | The system shall let a user view the list of their events with title, time and status. | `User.getEvents()` |
| **FR6** | The system shall let a user set a reminder time (minutes before the event) and shall schedule that reminder. | `ReminderScheduler.scheduleReminder()`, `Reminder` |
| **FR7** | The system shall send a reminder to the user at the trigger time through the configured channel (email or push) and mark the event as notified. | `checkDueReminders()`, `NotificationService.sendReminder()`, `Event.markNotified()` |
| **FR8** | The system shall manage the event lifecycle (CREATED → SCHEDULED → NOTIFIED → COMPLETED / CANCELLED) and allow a user to cancel an event. | `EventStatus`, `Event.cancel()`, `Event.complete()` |
| **FR9** | *(Optional)* The system shall let a user share an event by inviting others by email; invitees can accept or decline. | `EventService.shareEvent()`, `Invitation`, `InvitationStatus` |
| **FR10** | *(Optional)* The system shall let an admin lock user accounts and view a system report. | `Admin.lockUser()`, `Admin.viewSystemReport()` |

## 2.3 Non-Functional Requirements (At least 3 NFRs)
| ID | Category | Requirement | Measure |
| :--- | :--- | :--- | :--- |
| **NFR1** | Performance | Create, edit, delete and list operations shall respond quickly under normal load. | ≤ 2 s for 95% of requests |
| **NFR2** | Reliability / Timeliness | Reminders shall be delivered on time, and the scheduler shall remain available. | Delivered within ±60 s of trigger time; ≥ 99% availability |
| **NFR3** | Security | Passwords shall be stored only as hashes; a user may only modify their own events; data shall be sent over HTTPS. | No plain-text passwords; ownership check on every write |
| **NFR4** | Usability | A new user shall be able to create an event with a reminder in a single form, with clear error messages. | ≤ 3 steps; no training needed |
| **NFR5** | Maintainability | The code shall follow a layered structure with single-responsibility classes and unit-tested business logic. | ≥ 70% unit-test coverage of the service layer |

## 2.4 User Stories & Acceptance Criteria (At least 5 Stories)
> Format: *As a [type of user], I want [goal] so that [benefit].*

1. **US1:** As a **user**, I want to create an event with a title, description, date, time and optional location so that I can keep track of what I need to attend.
   - **Acceptance Criteria:**
     - Given a valid title and a future start time, when I submit, the event is saved with status `CREATED` and a success message appears.
     - Given an empty title or a date in the past, no event is saved and a validation error is shown.
     - The location field may be left empty.
2. **US2:** As a **user**, I want to edit an existing event so that I can correct or update its details when plans change.
   - **Acceptance Criteria:**
     - Changed fields are saved and shown in the event list.
     - If the start time or reminder offset changes, the reminder is rescheduled.
     - Invalid values are rejected using the same rules as creation.
3. **US3:** As a **user**, I want to delete an event so that outdated events no longer clutter my calendar or notify me.
   - **Acceptance Criteria:**
     - After confirmation, the event and its reminders are removed and no longer listed.
     - No reminder is sent for a deleted event.
     - Another user cannot delete my event.
4. **US4:** As a **registered user**, I want to log in and see my upcoming events so that I can plan my schedule at a glance.
   - **Acceptance Criteria:**
     - With valid credentials I see my events sorted by start time, with title, time and status.
     - With invalid credentials an error is shown and no event data is displayed.
5. **US5:** As a **user**, I want to receive a reminder before an event so that I do not forget or miss it.
   - **Acceptance Criteria:**
     - For an event at 10:00 with `remindBefore = 10`, a notification is triggered at 09:50 (±1 min).
     - After sending, the reminder is marked sent and the event status becomes `NOTIFIED`.
     - No reminder is sent if `remindBefore` is not set or the event is cancelled.
6. **US6:** As a **user**, I want to cancel an event so that it is marked as no longer happening and I stop receiving reminders for it.
   - **Acceptance Criteria:**
     - A `CREATED`, `SCHEDULED` or `NOTIFIED` event changes to `CANCELLED`.
     - Pending reminders for that event are not sent.
7. **US7** *(Optional)*: As a **user**, I want to share an event by inviting others so that friends and colleagues can attend and be reminded too.
   - **Acceptance Criteria:**
     - For a valid email, an `Invitation` with status `PENDING` is created and the invitee is notified.
     - When the invitee accepts or declines, the status becomes `ACCEPTED` or `DECLINED`.
     - An invalid email shows an error and no invitation is sent.
8. **US8** *(Optional)*: As an **admin**, I want to lock accounts and view system reports so that I can handle misuse and monitor the system.
   - **Acceptance Criteria:**
     - A locked account cannot log in.
     - The report shows counts of users, events and reminders sent.
     - Non-admin users are denied access.

## 2.5 MoSCoW Prioritization
| Priority | Requirements / Features | Rationale |
| :--- | :--- | :--- |
| **Must have** | FR1 login, FR2 create, FR3 edit, FR4 delete, FR5 view, FR6 schedule reminder, FR7 send reminder | The core purpose of SERS: managing events and receiving reminders. |
| **Should have** | FR8 full lifecycle and cancel; NFR1–NFR5 | Completes the event model and ensures quality; a basic version works without cancel. |
| **Could have** | FR9 share / invite; FR10 admin functions | Optional per the specification; add value but are not essential to the core flow. |
| **Won't have** *(this release)* | Recurring events; third-party calendar sync (e.g. Google Calendar); SMS reminders; file attachments | Outside the concept scope; candidates for future releases. |

## 2.6 Requirement Traceability Matrix *(Optional)*
Diagram references: **Fig. 4.1** Sequence Diagram (create event) — `../diagrams/Sequence diagram.png`; **Fig. 4.2** State Diagram (event lifecycle) — `../diagrams/State machine diagram.png`; **Fig. 4.3** Class Diagram — `../diagrams/Class diagram.png`.

| FR ID | User Story | Related UML Diagram | Key classes / methods |
| :--- | :--- | :--- | :--- |
| FR1 | US4 | Fig. 4.3 | `Account`, `User` |
| FR2 | US1 | Fig. 4.1, Fig. 4.2 (Created), Fig. 4.3 | `EventService.createEvent`, `validate`, `EventRepository.save` |
| FR3 | US2 | Fig. 4.2 (`updateEvent` in Scheduled), Fig. 4.3 | `EventService.updateEvent` |
| FR4 | US3 | Fig. 4.3 | `EventService.deleteEvent`, `EventRepository.delete` |
| FR5 | US4 | Fig. 4.3 | `User.getEvents` |
| FR6 | US1, US5 | Fig. 4.1 (opt block), Fig. 4.2 (Created → Scheduled) | `ReminderScheduler.scheduleReminder`, `Reminder` |
| FR7 | US5 | Fig. 4.2 (Scheduled → Notified), Fig. 4.3 | `checkDueReminders`, `NotificationService.sendReminder`, `EmailChannel`, `PushChannel` |
| FR8 | US6 | Fig. 4.2, Fig. 4.3 | `Event.cancel`, `Event.complete`, `EventStatus` |
| FR9 | US7 | Fig. 4.3 | `EventService.shareEvent`, `Invitation`, `InvitationStatus` |
| FR10 | US8 | Fig. 4.3 | `Admin.lockUser`, `Admin.viewSystemReport` |