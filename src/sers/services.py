"""Business-logic layer: EventService, ReminderScheduler, NotificationService.

Implements the two main flows chosen for section 6:
    * Create Event (+ optional reminder)  - FR2, FR6, US1
    * Send Reminder                       - FR7, US5
plus cancel / delete with the NFR3 ownership check (US3, US6).
"""

from __future__ import annotations

import heapq
import logging
import uuid
from datetime import datetime, timezone
from typing import Callable, Iterable, List, Optional, Protocol, Tuple

from .exceptions import (
    EventNotFoundError, InvalidReminderError, NotificationConfigError,
    NotificationDeliveryError, OwnershipError, SersError,
)
from .models import Event, EventDTO, EventStatus, Reminder
from .repositories import EventRepository, ReminderRepository
from .validation import check_remind_before, validate_event_dto

logger = logging.getLogger(__name__)
Clock = Callable[[], datetime]


def _utc_now() -> datetime:
    """Default clock: timezone-aware UTC."""
    return datetime.now(timezone.utc)


class NotificationChannel(Protocol):
    """Structural type of EmailChannel / PushChannel (Fig. 4.3)."""

    def send(self, to: str, message: str) -> bool:
        """Delivers ``message`` to user ``to``; returns True on success."""


class NotificationService:
    """Delivers a reminder through the first channel that succeeds (FR7)."""

    def __init__(self, channels: Iterable[NotificationChannel], events: EventRepository) -> None:
        """Initializes the service.

        Args:
            channels: One or more channels, tried in order (1..* in the diagram).
            events: Repository used to persist the NOTIFIED status.

        Raises:
            NotificationConfigError: If ``channels`` is empty.
        """
        self._channels: List[NotificationChannel] = list(channels or [])
        if not self._channels:
            raise NotificationConfigError("At least one notification channel is required.")
        self._events = events

    def send_reminder(self, reminder: Reminder, event: Event) -> bool:
        """Sends the reminder, then marks it sent and the event NOTIFIED.

        State is changed only *after* a successful delivery, so a failed send
        leaves the reminder pending and it is retried on the next tick.

        Args:
            reminder: The due reminder.
            event: The event it belongs to (owner = recipient).

        Returns:
            True when delivered.

        Raises:
            NotificationDeliveryError: If every channel failed or raised.
        """
        message = f"Reminder: '{event.title}' starts at {event.start_time:%Y-%m-%d %H:%M}."
        for channel in self._channels:
            try:
                if channel.send(event.owner_id, message):
                    reminder.is_sent = True
                    event.mark_notified()
                    self._events.save(event)
                    return True
            except Exception:  # noqa: BLE001 - a broken channel must not stop the others
                logger.exception("Channel %s failed", type(channel).__name__)
        raise NotificationDeliveryError(f"All channels failed for reminder '{reminder.reminder_id}'.")


class ReminderScheduler:
    """Schedules reminders and finds the due ones efficiently (FR6, FR7)."""

    def __init__(self, reminders: ReminderRepository, events: EventRepository,
                 notifier: NotificationService, clock: Clock = _utc_now) -> None:
        """Initializes the scheduler and builds the in-memory due-time index.

        Args:
            reminders: Reminder store (source of truth).
            events: Event store, used to skip cancelled / deleted events.
            notifier: Service that performs the actual delivery.
            clock: Time source; inject a fake one in tests.
        """
        self._reminders, self._events = reminders, events
        self._notifier, self._clock = notifier, clock
        # Min-heap of (trigger_time, reminder_id). The tuple order makes the
        # soonest trigger the root, so checkDueReminders() peeks heap[0] in
        # O(1) and stops at the first future entry. Cost per tick:
        # O(k log n) for k due reminders, versus O(n) for scanning all n.
        self._heap: List[Tuple[datetime, str]] = []
        self.rebuild_index()

    def rebuild_index(self) -> None:
        """Rebuilds the heap from persisted pending reminders (e.g. after restart).

        ``heapify`` is O(n) and avoids n separate O(log n) pushes.
        """
        self._heap = [(r.trigger_time, r.reminder_id) for r in self._reminders.find_pending()]
        heapq.heapify(self._heap)

    def schedule_reminder(self, event: Event, minutes: int) -> Reminder:
        """Creates a reminder ``minutes`` before ``event`` starts and indexes it.

        Args:
            event: The (already saved) event.
            minutes: Offset in whole minutes.

        Returns:
            The stored Reminder.

        Raises:
            InvalidReminderError: If the offset is invalid or already in the past.
        """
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

    def cancel_reminders(self, event_id: str) -> int:
        """Deletes an event's reminders; returns how many were removed.

        Heap entries are *not* removed (that would be O(n)). They become
        tombstones that ``check_due_reminders`` drops lazily when popped, since
        the repository lookup then returns None.
        """
        return self._reminders.delete_by_event(event_id)

    def check_due_reminders(self, now: Optional[datetime] = None) -> int:
        """Sends every reminder whose trigger time has passed (run every ~30 s).

        Args:
            now: Override for the current time (defaults to the clock).

        Returns:
            Number of reminders delivered in this tick.
        """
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


class EventService:
    """Application service for creating, cancelling and deleting events."""

    def __init__(self, events: EventRepository, scheduler: ReminderScheduler,
                 clock: Clock = _utc_now) -> None:
        """Initializes the service.

        Args:
            events: Event store.
            scheduler: Reminder scheduler.
            clock: Time source; inject a fake one in tests.
        """
        self._events, self._scheduler, self._clock = events, scheduler, clock

    def create_event(self, user_id: str, dto: EventDTO) -> Event:
        """Creates an event and, if requested, schedules its reminder (US1).

        Args:
            user_id: Authenticated owner (resolved by the auth middleware).
            dto: Validated-here input data.

        Returns:
            The saved Event (CREATED, or SCHEDULED when a reminder was set).

        Raises:
            InvalidEventError: Title/time rules violated.
            InvalidReminderError: Bad reminder offset.
            ValueError: If ``user_id`` is blank (programming error upstream).
        """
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

    def _owned_event(self, user_id: str, event_id: str) -> Event:
        """Loads an event and enforces ownership (NFR3).

        Raises:
            EventNotFoundError: Unknown id.
            OwnershipError: Event belongs to another user.
        """
        event = self._events.find_by_id(event_id)
        if event is None:
            raise EventNotFoundError(event_id)
        if event.owner_id != user_id:
            raise OwnershipError(user_id, event_id)
        return event

    def cancel_event(self, user_id: str, event_id: str) -> Event:
        """Cancels an owned event and drops its pending reminders (US6)."""
        event = self._owned_event(user_id, event_id)
        event.cancel()
        self._scheduler.cancel_reminders(event_id)
        self._events.save(event)
        return event

    def delete_event(self, user_id: str, event_id: str) -> None:
        """Deletes an owned event together with its reminders (US3)."""
        self._owned_event(user_id, event_id)
        self._scheduler.cancel_reminders(event_id)
        self._events.delete(event_id)
