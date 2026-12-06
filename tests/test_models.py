"""Unit tests for the Event state machine and Reminder helpers (FR8)."""

from datetime import timedelta

import pytest

from conftest import T0
from sers import Event, EventStatus, InvalidStateTransitionError, Reminder


def ev():
    return Event("e1", "u1", "t", T0 + timedelta(hours=1))


def test_happy_path_lifecycle():
    e = ev()
    e.schedule(); e.schedule()          # self-loop allowed (re-schedule)
    e.mark_notified(); e.complete()
    assert e.status is EventStatus.COMPLETED


@pytest.mark.parametrize("action", ["mark_notified", "complete"])
def test_illegal_transitions_from_created(action):
    with pytest.raises(InvalidStateTransitionError):
        getattr(ev(), action)()


def test_completed_and_cancelled_are_terminal():
    e = ev(); e.cancel()
    for action in ("schedule", "mark_notified", "complete", "cancel"):
        with pytest.raises(InvalidStateTransitionError):
            getattr(e, action)()


def test_reminder_trigger_and_is_due():
    e = ev()
    r = Reminder.for_event("r1", e, 10)
    assert r.get_trigger_time() == e.start_time - timedelta(minutes=10)
    assert not r.is_due(r.trigger_time - timedelta(seconds=1))
    assert r.is_due(r.trigger_time)
    r.is_sent = True
    assert not r.is_due(r.trigger_time)
