"""Data-access layer: repository interfaces plus in-memory (mock) stores.

The service layer only sees the abstract classes, so swapping the dict-based
stores for SQLAlchemy/SQLite (see architecture, section 5) touches no business
logic (NFR5).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Set

from .models import Event, Reminder


class EventRepository(ABC):
    """Persistence contract for events (matches the <<Interface>> in Fig. 4.3)."""

    @abstractmethod
    def save(self, event: Event) -> str:
        """Inserts or updates ``event`` and returns its id."""

    @abstractmethod
    def find_by_id(self, event_id: str) -> Optional[Event]:
        """Returns the event, or None if unknown."""

    @abstractmethod
    def delete(self, event_id: str) -> None:
        """Removes the event; deleting an unknown id is a no-op."""


class ReminderRepository(ABC):
    """Persistence contract for reminders."""

    @abstractmethod
    def save(self, reminder: Reminder) -> str:
        """Inserts or updates ``reminder`` and returns its id."""

    @abstractmethod
    def find_by_id(self, reminder_id: str) -> Optional[Reminder]:
        """Returns the reminder, or None if unknown."""

    @abstractmethod
    def delete_by_event(self, event_id: str) -> int:
        """Deletes every reminder of an event and returns how many were removed."""

    @abstractmethod
    def find_pending(self) -> List[Reminder]:
        """Returns all unsent reminders (used to rebuild the scheduler index)."""


class InMemoryEventRepository(EventRepository):
    """Dict-backed EventRepository for tests and the concept demo."""

    def __init__(self) -> None:
        """Creates an empty store."""
        self._events: Dict[str, Event] = {}

    def save(self, event: Event) -> str:
        """See :meth:`EventRepository.save`."""
        self._events[event.event_id] = event
        return event.event_id

    def find_by_id(self, event_id: str) -> Optional[Event]:
        """See :meth:`EventRepository.find_by_id`."""
        return self._events.get(event_id)

    def delete(self, event_id: str) -> None:
        """See :meth:`EventRepository.delete`."""
        self._events.pop(event_id, None)


class InMemoryReminderRepository(ReminderRepository):
    """Dict-backed ReminderRepository with a secondary event_id index.

    The ``event_id -> {reminder_id}`` index makes ``delete_by_event`` O(r) in
    the number of reminders of *that* event instead of a full O(n) table scan.
    """

    def __init__(self) -> None:
        """Creates an empty store."""
        self._reminders: Dict[str, Reminder] = {}
        self._by_event: Dict[str, Set[str]] = {}

    def save(self, reminder: Reminder) -> str:
        """See :meth:`ReminderRepository.save`."""
        self._reminders[reminder.reminder_id] = reminder
        self._by_event.setdefault(reminder.event_id, set()).add(reminder.reminder_id)
        return reminder.reminder_id

    def find_by_id(self, reminder_id: str) -> Optional[Reminder]:
        """See :meth:`ReminderRepository.find_by_id`."""
        return self._reminders.get(reminder_id)

    def delete_by_event(self, event_id: str) -> int:
        """See :meth:`ReminderRepository.delete_by_event`."""
        ids = self._by_event.pop(event_id, set())
        for rid in ids:
            self._reminders.pop(rid, None)
        return len(ids)

    def find_pending(self) -> List[Reminder]:
        """See :meth:`ReminderRepository.find_pending`."""
        return [r for r in self._reminders.values() if not r.is_sent]
