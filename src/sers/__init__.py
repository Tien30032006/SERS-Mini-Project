"""Smart Event Reminder System (SERS) - sample implementation for TV4.

Scope: FR2 (create event), FR6 (schedule reminder), FR7 (send reminder),
FR8 (lifecycle / cancel) and FR4 (delete with ownership check).
"""

from .exceptions import (
    EventNotFoundError,
    InvalidEventError,
    InvalidReminderError,
    InvalidStateTransitionError,
    NotificationConfigError,
    NotificationDeliveryError,
    OwnershipError,
    SersError,
    ValidationError,
)
from .models import Event, EventDTO, EventStatus, Reminder
from .repositories import (
    EventRepository,
    InMemoryEventRepository,
    InMemoryReminderRepository,
    ReminderRepository,
)
from .services import EventService, NotificationService, ReminderScheduler

__all__ = [
    "Event", "EventDTO", "EventRepository", "EventService", "EventStatus",
    "EventNotFoundError", "InMemoryEventRepository", "InMemoryReminderRepository",
    "InvalidEventError", "InvalidReminderError", "InvalidStateTransitionError",
    "NotificationConfigError", "NotificationDeliveryError", "NotificationService",
    "OwnershipError", "Reminder", "ReminderRepository", "ReminderScheduler",
    "SersError", "ValidationError",
]
