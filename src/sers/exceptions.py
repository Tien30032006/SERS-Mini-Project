"""Structured exception hierarchy for SERS.

Every error raised on purpose by the SERS service layer derives from
:class:`SersError`, so the API controller can use one ``except SersError``
clause and map subclasses to HTTP status codes (400 / 403 / 404 / 409 / 502).
"""

from __future__ import annotations

from typing import List, Optional, Sequence


class SersError(Exception):
    """Base class for all expected SERS errors."""


class ValidationError(SersError):
    """Input failed validation.

    Validators collect *all* problems before raising, so the UI can show every
    message at once (NFR4: clear error messages) instead of one per submit.

    Attributes:
        errors: Human-readable messages, one per violated rule.
    """

    def __init__(self, errors: Sequence[str]) -> None:
        """Initializes the error.

        Args:
            errors: Non-empty sequence of validation messages.
        """
        self.errors: List[str] = list(errors) or ["Invalid input."]
        super().__init__("; ".join(self.errors))


class InvalidEventError(ValidationError):
    """Event data violates FR2 rules (empty title, past start time, ...)."""


class InvalidReminderError(ValidationError):
    """Reminder offset is missing, non-integer, NaN, out of range or in the past."""


class OwnershipError(SersError):
    """A user tried to modify an event owned by someone else (NFR3)."""

    def __init__(self, user_id: str, event_id: str) -> None:
        """Initializes the error.

        Args:
            user_id: The user who attempted the operation.
            event_id: The event that belongs to a different user.
        """
        self.user_id = user_id
        self.event_id = event_id
        super().__init__(f"User '{user_id}' does not own event '{event_id}'.")


class EventNotFoundError(SersError):
    """No event exists with the requested identifier."""

    def __init__(self, event_id: str) -> None:
        """Initializes the error.

        Args:
            event_id: The identifier that could not be resolved.
        """
        self.event_id = event_id
        super().__init__(f"Event '{event_id}' was not found.")


class InvalidStateTransitionError(SersError):
    """A lifecycle transition is not allowed by the state diagram (FR8)."""

    def __init__(self, action: str, current: str, allowed: Optional[Sequence[str]] = None) -> None:
        """Initializes the error.

        Args:
            action: Name of the attempted transition, e.g. ``"cancel"``.
            current: Name of the current status.
            allowed: Statuses from which ``action`` would have been legal.
        """
        self.action, self.current = action, current
        hint = f" (allowed from: {', '.join(allowed)})" if allowed else ""
        super().__init__(f"Cannot {action} an event in status {current}{hint}.")


class NotificationConfigError(SersError):
    """NotificationService was built without any usable channel."""


class NotificationDeliveryError(SersError):
    """Every configured channel failed to deliver a reminder."""
