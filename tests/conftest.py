"""Shared pytest fixtures: fake clock, fake channels and wired-up services."""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sers import (EventService, InMemoryEventRepository, InMemoryReminderRepository,  # noqa: E402
                  NotificationService, ReminderScheduler)

T0 = datetime(2026, 12, 12, 8, 0, tzinfo=timezone.utc)


class FakeClock:
    """Mutable clock so tests control time without sleeping."""

    def __init__(self, now: datetime = T0) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **kwargs) -> None:
        self.now += timedelta(**kwargs)


class FakeChannel:
    """Records messages; can be told to fail or raise."""

    def __init__(self, ok: bool = True, raises: bool = False) -> None:
        self.ok, self.raises, self.sent = ok, raises, []

    def send(self, to: str, message: str) -> bool:
        if self.raises:
            raise RuntimeError("smtp down")
        if self.ok:
            self.sent.append((to, message))
        return self.ok


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def channel():
    return FakeChannel()


@pytest.fixture
def stack(clock, channel):
    events, reminders = InMemoryEventRepository(), InMemoryReminderRepository()
    notifier = NotificationService([channel], events)
    scheduler = ReminderScheduler(reminders, events, notifier, clock)
    service = EventService(events, scheduler, clock)
    return {"events": events, "reminders": reminders, "scheduler": scheduler,
            "service": service, "notifier": notifier}
