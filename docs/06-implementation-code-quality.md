# 6. Implementation & Code Quality
> **Owner:** TV4 *(3 points — Expected length: 1–2 pages)*

## 6.1 Code Listing (~100–150 lines)
- **Demonstrated Feature:** Create Event & Schedule Reminder (FR2, FR6, US1) and Send Reminder (FR7, US5).
- **Full source:** `../src/sers/` (`exceptions.py`, `models.py`, `validation.py`, `repositories.py`, `services.py`). Class and method names follow the UML (Fig. 4.3) and the architecture (Section 5): `EventService.create_event`, `ReminderScheduler.schedule_reminder` / `check_due_reminders`, `NotificationService.send_reminder`, `Event.mark_notified`.
- **Listing below:** the core path only (~93 lines, docstrings omitted for space; the files in `../src/` contain complete Google-style docstrings).

**Listing 6.1 – Validation (`validation.py`)**
```python
def check_remind_before(minutes: object) -> List[str]:
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        kind = "NaN" if isinstance(minutes, float) and math.isnan(minutes) else type(minutes).__name__
        return [f"remind_before must be a whole number of minutes (got {kind})."]
    if not 1 <= minutes <= MAX_REMIND_BEFORE_MINUTES:
        return [f"remind_before must be between 1 and {MAX_REMIND_BEFORE_MINUTES} minutes."]
    return []

def validate_event_dto(dto: Optional[EventDTO], now: datetime) -> None:
    if dto is None:
        raise InvalidEventError(["Event data is required."])

    errors: List[str] = []
    if not isinstance(dto.title, str) or not dto.title.strip():
        errors.append("Title must not be empty.")
    elif len(dto.title.strip()) > MAX_TITLE_LENGTH:
        errors.append(f"Title must be at most {MAX_TITLE_LENGTH} characters.")

    if not isinstance(dto.start_time, datetime):
        errors.append("Start time is required.")
    elif _is_aware(dto.start_time) != _is_aware(now):
        # Comparing naive and aware datetimes raises TypeError deep inside the
        # scheduler; failing here gives the user an actionable message instead.
        errors.append("Start time must use the same timezone convention as the system clock.")
    elif dto.start_time <= now:
        errors.append("Start time must be in the future.")
    elif dto.end_time is not None and not (
        isinstance(dto.end_time, datetime) and dto.end_time > dto.start_time
    ):
        errors.append("End time must be after the start time.")

    if errors:
        raise InvalidEventError(errors)

    if dto.remind_before is not None:
        reminder_errors = check_remind_before(dto.remind_before)
        if not reminder_errors and dto.start_time - now < timedelta(minutes=dto.remind_before):
            reminder_errors = ["Reminder time would already be in the past."]
        if reminder_errors:
            raise InvalidReminderError(reminder_errors)
```

**Listing 6.2 – Create Event & Schedule Reminder (`services.py`)**
```python
def create_event(self, user_id: str, dto: EventDTO) -> Event:
    if not user_id or not str(user_id).strip():
        raise ValueError("user_id must be a non-empty string.")
    validate_event_dto(dto, self._clock())  # fail fast: nothing is saved on error
    event = Event(uuid.uuid4().hex, user_id, dto.title.strip(), dto.start_time,
                  dto.description or "", dto.end_time, dto.location)
    self._events.save(event)
    if dto.remind_before is not None:
        try:
            self._scheduler.schedule_reminder(event, dto.remind_before)
        except SersError:
            self._events.delete(event.event_id)  # roll back: no half-created event
            raise
    return event

def schedule_reminder(self, event: Event, minutes: int) -> Reminder:
    errors = check_remind_before(minutes)
    if errors:
        raise InvalidReminderError(errors)
    reminder = Reminder.for_event(uuid.uuid4().hex, event, minutes)
    if reminder.trigger_time <= self._clock():
        raise InvalidReminderError(["Reminder time would already be in the past."])
    self._reminders.save(reminder)
    heapq.heappush(self._heap, (reminder.trigger_time, reminder.reminder_id))
    event.schedule()
    self._events.save(event)
    return reminder
```

**Listing 6.3 – Send Reminder (`services.py`)**
```python
def check_due_reminders(self, now: Optional[datetime] = None) -> int:
    now = now or self._clock()
    sent, retry = 0, []
    while self._heap and self._heap[0][0] <= now:
        _, reminder_id = heapq.heappop(self._heap)
        reminder = self._reminders.find_by_id(reminder_id)
        event = self._events.find_by_id(reminder.event_id) if reminder else None
        # Tombstone, already sent, or cancelled/deleted event -> skip (US5).
        if reminder is None or reminder.is_sent or event is None \
                or event.status is not EventStatus.SCHEDULED:
            continue
        try:
            sent += bool(self._notifier.send_reminder(reminder, event))
        except NotificationDeliveryError:
            retry.append((reminder.trigger_time, reminder_id))
    # Re-queue failures only after the loop; pushing inside it would
    # re-pop the same overdue entry forever.
    for item in retry:
        heapq.heappush(self._heap, item)
    return sent
```

**Listing 6.4 – Lifecycle guard (`models.py`)**
```python
def _transition(self, action: str, allowed: set, target: EventStatus) -> None:
    if self.status not in allowed:
        raise InvalidStateTransitionError(
            action, self.status.name, sorted(s.name for s in allowed)
        )
    self.status = target
```

**Design notes:** the scheduler keeps a min-heap keyed by trigger time, so each tick costs O(k log n) for k due reminders instead of an O(n) scan; cancelled reminders are skipped lazily when popped (no O(n) heap removal). Clock, repositories and channels are injected, so tests need no `sleep()` or database. Errors use a structured hierarchy (`SersError` → `InvalidEventError`, `InvalidReminderError`, `OwnershipError`, `InvalidStateTransitionError`, …).

## 6.2 Code Inspection Summary (Peer Review)
> Team members (Leader, TV1, TV2, TV3) peer-review TV4's code to identify **3–5 small issues** (naming, readability, missing validation/edge-case checks).

| No. | Location (Line / Function) | Issue Identified | Reviewer | Suggested Fix |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `validation.py` L42 / `check_remind_before` | `remind_before=True` passes as 1 minute because `bool` is a subclass of `int`; floats such as NaN/inf were also unchecked (missing validation) | *(Reviewer name — to confirm via PR)* | Reject `bool` explicitly and accept only whole `int` values |
| 2 | `validation.py` L72 / `validate_event_dto` | Naive vs. timezone-aware datetime raised a raw `TypeError` deep in the scheduler (edge case) | *(Reviewer name — to confirm via PR)* | Detect the mismatch up front and return a clear message |
| 3 | `services.py` L196–223 / `create_event` | Event was saved before scheduling; if scheduling failed, an orphan event stayed in the store | *(Reviewer name — to confirm via PR)* | Wrap scheduling in `try/except SersError` and delete the event (rollback) |
| 4 | `services.py` L164–174 / `check_due_reminders` | A reminder popped from the queue was lost when delivery failed (reliability, NFR2) | *(Reviewer name — to confirm via PR)* | Re-queue failures after the loop; change state only after a successful send |
| 5 | `validation.py` L20 / `MAX_REMIND_BEFORE_MINUTES` | Magic number `10080` and a helper with an in-function import (readability) | *(Reviewer name — to confirm via PR)* | Named constant and a normal top-level `timedelta` import |

> *Note: findings were first collected by TV4 against a review checklist; teammates should confirm or add comments via Pull Request, then fill in the Reviewer column.*

## 6.3 Code Smells & Refactoring (2 Code Smells)
1. **Code Smell 1: Duplicate Logic (`Event` lifecycle methods)**
   - **Before refactoring:** each transition repeated the same guard.
     ```python
     def cancel(self):
         if self.status not in (EventStatus.CREATED, EventStatus.SCHEDULED, EventStatus.NOTIFIED):
             raise InvalidStateTransitionError("cancel", self.status.name)
         self.status = EventStatus.CANCELLED

     def complete(self):
         if self.status != EventStatus.NOTIFIED:
             raise InvalidStateTransitionError("complete", self.status.name)
         self.status = EventStatus.COMPLETED
     # ...same if/raise repeated in schedule() and mark_notified()
     ```
   - **After refactoring:** one `_transition(action, allowed, target)` helper (Listing 6.4); each public method is one line, and the error message lists the allowed states.
     ```python
     def cancel(self) -> None:
         self._transition("cancel", {EventStatus.CREATED, EventStatus.SCHEDULED, EventStatus.NOTIFIED},
                          EventStatus.CANCELLED)
     ```
2. **Code Smell 2: Long Method / Duplicate Validation (`create_event`, `schedule_reminder`)**
   - **Before refactoring:** `create_event` mixed title checks, date checks, reminder-range checks and persistence in one long method, and the reminder-range check was copied into `schedule_reminder`.
   - **After refactoring:** validation moved to `validation.py` (`validate_event_dto`, `check_remind_before`), shared by both callers and reusable by the future `update_event` (US2). `create_event` is now 14 lines (Listing 6.2).
