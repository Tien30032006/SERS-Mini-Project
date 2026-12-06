"""Black-box + white-box tests for Create Event (FR2, FR6, US1)."""

from datetime import timedelta

import pytest

from conftest import T0
from sers import EventDTO, EventStatus, InvalidEventError, InvalidReminderError

FUTURE = T0 + timedelta(hours=2)


def dto(**kw):
    base = dict(title="Team meeting", start_time=FUTURE)
    base.update(kw)
    return EventDTO(**base)


def test_t1_valid_event_is_created(stack):
    event = stack["service"].create_event("u1", dto())
    assert event.status is EventStatus.CREATED
    assert stack["events"].find_by_id(event.event_id) is event


def test_t2_empty_title_rejected_and_nothing_saved(stack):
    with pytest.raises(InvalidEventError) as exc:
        stack["service"].create_event("u1", dto(title="   "))
    assert "Title must not be empty." in exc.value.errors
    assert stack["events"]._events == {}


def test_t4_past_start_time_rejected(stack):
    with pytest.raises(InvalidEventError, match="future"):
        stack["service"].create_event("u1", dto(start_time=T0 - timedelta(minutes=1)))


def test_all_errors_reported_together(stack):
    with pytest.raises(InvalidEventError) as exc:
        stack["service"].create_event("u1", dto(title="", end_time=None, start_time=T0))
    assert len(exc.value.errors) == 2  # empty title AND start not in the future


def test_location_optional(stack):
    assert stack["service"].create_event("u1", dto(location=None)).location is None


def test_end_before_start_rejected(stack):
    with pytest.raises(InvalidEventError, match="End time"):
        stack["service"].create_event("u1", dto(end_time=FUTURE - timedelta(minutes=5)))


def test_none_dto_and_blank_user_handled(stack):
    with pytest.raises(InvalidEventError):
        stack["service"].create_event("u1", None)
    with pytest.raises(ValueError):
        stack["service"].create_event("  ", dto())


def test_naive_datetime_rejected_with_clear_message(stack):
    with pytest.raises(InvalidEventError, match="timezone"):
        stack["service"].create_event("u1", dto(start_time=FUTURE.replace(tzinfo=None)))


def test_title_too_long(stack):
    with pytest.raises(InvalidEventError, match="at most"):
        stack["service"].create_event("u1", dto(title="x" * 201))


def test_t5_reminder_makes_event_scheduled(stack):
    event = stack["service"].create_event("u1", dto(remind_before=10))
    assert event.status is EventStatus.SCHEDULED
    assert len(stack["reminders"].find_pending()) == 1


@pytest.mark.parametrize("bad", [0, -5, 10_081, 1.5, float("nan"), float("inf"), "10", True])
def test_t8_invalid_remind_before_rejected_and_rolled_back(stack, bad):
    with pytest.raises(InvalidReminderError):
        stack["service"].create_event("u1", dto(remind_before=bad))
    assert stack["events"]._events == {}


def test_reminder_in_past_rejected(stack):
    with pytest.raises(InvalidReminderError, match="past"):
        stack["service"].create_event("u1", dto(remind_before=180))  # event in 120 min


def test_scheduler_rolls_back_event_on_failure(stack):
    """White-box: if scheduling fails after save, the event must be deleted."""
    event_dto = dto(remind_before=10)
    scheduler = stack["scheduler"]
    scheduler.schedule_reminder = lambda *a, **k: (_ for _ in ()).throw(
        InvalidReminderError(["boom"]))
    with pytest.raises(InvalidReminderError):
        stack["service"].create_event("u1", event_dto)
    assert stack["events"]._events == {}
