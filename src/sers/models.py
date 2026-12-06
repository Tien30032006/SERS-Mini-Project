"""Domain model: Event, Reminder, EventStatus and the EventDTO input object.

Names follow the class diagram (Fig. 4.3) one-to-one, in PEP 8 snake_case.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from .exceptions import InvalidStateTransitionError


class EventStatus(enum.Enum):
    """Event lifecycle states (state diagram, Fig. 4.2)."""

    CREATED = "CREATED"
    SCHEDULED = "SCHEDULED"
    NOTIFIED = "NOTIFIED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class EventDTO:
    """Immutable input carrier from the UI to EventService.createEvent().

    Attributes:
        title: Event title (required, non-blank).
        description: Free text, may be empty.
        start_time: When the event starts.
        end_time: Optional end; must be after ``start_time`` if given.
        location: Optional location text (the 0..1 Location of the diagram).
        remind_before: Optional reminder offset in whole minutes.
    """

    title: str
    start_time: datetime
    description: str = ""
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    remind_before: Optional[int] = None


@dataclass
class Event:
    """A calendar event owned by one user.

    The ``__slots__``-free dataclass is fine here; SERS holds at most a few
    thousand events per user, so per-instance overhead is not a concern.
    """

    event_id: str
    owner_id: str
    title: str
    start_time: datetime
    description: str = ""
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    status: EventStatus = EventStatus.CREATED

    # --- lifecycle transitions (state diagram) -------------------------------
    def _transition(self, action: str, allowed: set, target: EventStatus) -> None:
        """Moves to ``target`` if the current status is in ``allowed``.

        Centralising the guard keeps the four public transitions free of
        duplicated if/raise blocks (see refactoring smell #2 in section 6).

        Args:
            action: Public method name, used in the error message.
            allowed: Statuses from which the transition is legal.
            target: Status to enter.

        Raises:
            InvalidStateTransitionError: If the current status is not allowed.
        """
        if self.status not in allowed:
            raise InvalidStateTransitionError(
                action, self.status.name, sorted(s.name for s in allowed)
            )
        self.status = target

    def schedule(self) -> None:
        """CREATED/SCHEDULED -> SCHEDULED (re-scheduling is the self-loop)."""
        self._transition("schedule", {EventStatus.CREATED, EventStatus.SCHEDULED},
                         EventStatus.SCHEDULED)

    def mark_notified(self) -> None:
        """SCHEDULED -> NOTIFIED, called after a reminder was delivered."""
        self._transition("mark_notified", {EventStatus.SCHEDULED}, EventStatus.NOTIFIED)

    def complete(self) -> None:
        """NOTIFIED -> COMPLETED once the event has ended."""
        self._transition("complete", {EventStatus.NOTIFIED}, EventStatus.COMPLETED)

    def cancel(self) -> None:
        """CREATED/SCHEDULED/NOTIFIED -> CANCELLED (US6)."""
        self._transition(
            "cancel",
            {EventStatus.CREATED, EventStatus.SCHEDULED, EventStatus.NOTIFIED},
            EventStatus.CANCELLED,
        )


@dataclass
class Reminder:
    """A pending or delivered reminder for one event.

    The trigger time is computed once at construction time and stored, so the
    scheduler's hot loop never re-derives it (one subtraction saved per
    reminder per tick; also lets us use it as the heap key).
    """

    reminder_id: str
    event_id: str
    remind_before: int
    trigger_time: datetime
    is_sent: bool = False

    @classmethod
    def for_event(cls, reminder_id: str, event: Event, remind_before: int) -> "Reminder":
        """Builds a reminder whose trigger is ``remind_before`` minutes before start.

        Args:
            reminder_id: Unique identifier for the new reminder.
            event: The event to remind about.
            remind_before: Offset in whole minutes (already validated).

        Returns:
            A new, unsent Reminder.
        """
        return cls(reminder_id, event.event_id, remind_before,
                   event.start_time - timedelta(minutes=remind_before))

    def get_trigger_time(self) -> datetime:
        """Returns the moment this reminder should fire."""
        return self.trigger_time

    def is_due(self, now: datetime) -> bool:
        """Tells whether the reminder should fire at ``now``.

        Args:
            now: Current time; must have the same tz-awareness as the trigger.

        Returns:
            True if unsent and ``now >= trigger_time``.
        """
        return (not self.is_sent) and now >= self.trigger_time
