# 7. Software Testing & Quality Assurance
> **Owner:** TV4 *(3 points — Expected length: 1 page)*

## 7.1 Testing Scope
- **Selected Functions / User Stories:** US1 Create Event (FR2, FR6), US5 Receive Reminder (FR7), US3 / US6 Delete and Cancel with ownership check (FR4, FR8, NFR3).

## 7.2 Short Test Plan
- **Objective:** Verify that the selected user stories meet their acceptance criteria, that invalid input is rejected without saving data, and that reminders are sent once, on time, and never for cancelled or deleted events.
- **Test Level:** Unit (validators, Event state machine, Reminder) / Integration (EventService + ReminderScheduler + NotificationService + in-memory repositories) / System-style scenario (create → time passes → reminder sent).
- **Test Method:** Black-box (equivalence classes and boundaries on title, start time, `remind_before`) and White-box (scheduler branches: tombstones, retry, channel fallback, rollback).
- **Environment:** pytest; fake clock and fake channels (no `sleep`, no network); in-memory repositories. UI and real SMTP/FCM are out of scope.
- **Exit criteria:** all tests pass; service-layer coverage ≥ 70% (NFR5).

## 7.3 Test Cases (At least 3 Test Cases)
| Test ID | Description | Input | Expected Output | Test Type |
| :--- | :--- | :--- | :--- | :--- |
| **T1** | Create event with valid data (US1) | Title="Team meeting", start = now + 2 h | Event saved with status `CREATED` | Black-box |
| **T2** | Add event with missing title (US1) | Title="   " (empty), valid start | `InvalidEventError` "Title must not be empty."; nothing saved | Black-box |
| **T3** | Reminder delivery (US5) | Event start = 10:00, `remind_before`=10, Now=09:50 | 1 notification sent to the owner; event `NOTIFIED`; not sent again | System |
| **T4** | Start time in the past (US1) | start = now − 1 min | `InvalidEventError` "must be in the future" | Black-box (boundary) |
| **T5** | Create event with reminder (FR6) | valid event, `remind_before`=10 | Status `SCHEDULED`; 1 pending reminder | Integration |
| **T6** | No reminder for cancelled event (US5, US6) | create with reminder → `cancel_event` → Now=start | 0 notifications; status `CANCELLED` | Integration |
| **T7** | Other user cannot delete/cancel (US3, NFR3) | `delete_event("intruder", id)` | `OwnershipError`; event still stored | Integration (security) |
| **T8** | Invalid reminder offsets (FR6) | 0, −5, 10081, 1.5, NaN, inf, "10", True | `InvalidReminderError`; event rolled back | Black-box (equivalence) |
| **T9** | Failed delivery is retried (NFR2) | channel returns False, then True | Not `NOTIFIED` after failure; sent on next tick | White-box |
| **T10** | Illegal lifecycle transition (FR8) | `cancel()` twice | `InvalidStateTransitionError` | White-box |

Test IDs are in the pytest function names (`test_t1_…` … `test_t10_…`), so a single case can be run with e.g. `pytest -k t3`.

## 7.4 Test Evidence / Automation *(Optional)*
- Tests are automated with `pytest` in `../tests/` (`test_create_event.py`, `test_reminders.py`, `test_models.py`). Run from the repository root: `pip install -r requirements.txt` then `pytest --cov=src/sers`.
- Execution output:
  ```text
  40 passed in 0.12s
  src/sers/exceptions.py     100%
  src/sers/models.py         100%
  src/sers/repositories.py   100%
  src/sers/services.py        97%
  src/sers/validation.py      98%
  TOTAL                       99%
  ```
- Coverage (99% overall, 97% for the service layer) is above the 70% target of NFR5. Next step: run `pytest` automatically on every push with GitHub Actions so Pull Requests show the result.
