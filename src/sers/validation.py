"""Input validation shared by create (FR2) and, later, update (US2).

Validators *collect* messages instead of failing on the first problem, then
raise once. They are pure functions of their arguments (the clock is passed
in), which makes them trivially unit-testable without mocking time.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import List, Optional

from .exceptions import InvalidEventError, InvalidReminderError
from .models import EventDTO

MAX_TITLE_LENGTH = 200
# One week. Bounds the offset so timedelta(minutes=...) can never overflow and
# an absurd value cannot silently push the trigger time years into the past.
MAX_REMIND_BEFORE_MINUTES = 7 * 24 * 60


def _is_aware(value: datetime) -> bool:
    """True if ``value`` carries a usable UTC offset."""
    return value.tzinfo is not None and value.utcoffset() is not None


def check_remind_before(minutes: object) -> List[str]:
    """Validates a reminder offset and returns the list of problems.

    ``bool`` is rejected explicitly because ``isinstance(True, int)`` is True in
    Python and ``remind_before=True`` would otherwise mean "1 minute". Floats
    (including NaN / inf, which pass naive ``> 0`` checks inconsistently) are
    rejected as well: reminders are scheduled on a whole-minute grid.

    Args:
        minutes: Candidate offset in minutes.

    Returns:
        A list of messages; empty when the offset is valid.
    """
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        kind = "NaN" if isinstance(minutes, float) and math.isnan(minutes) else type(minutes).__name__
        return [f"remind_before must be a whole number of minutes (got {kind})."]
    if not 1 <= minutes <= MAX_REMIND_BEFORE_MINUTES:
        return [f"remind_before must be between 1 and {MAX_REMIND_BEFORE_MINUTES} minutes."]
    return []


def validate_event_dto(dto: Optional[EventDTO], now: datetime) -> None:
    """Validates an EventDTO against the FR2 / US1 acceptance criteria.

    Args:
        dto: Input object from the UI. ``None`` is handled gracefully.
        now: Reference time supplied by the caller (injected clock).

    Raises:
        InvalidEventError: With every violated rule listed in ``errors``.
        InvalidReminderError: If only the reminder offset is invalid.
    """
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

