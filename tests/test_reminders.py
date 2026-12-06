"""Tests for Send Reminder (FR7, US5), cancel (US6) and delete (US3)."""

from datetime import timedelta

import pytest

from conftest import T0, FakeChannel
from sers import (EventDTO, EventNotFoundError, EventStatus, InvalidStateTransitionError,
                  NotificationConfigError, NotificationService, OwnershipError)

START = T0 + timedelta(hours=2)


def make(stack, remind=10, user="u1"):
    return stack["service"].create_event(user, EventDTO("Exam", START, remind_before=remind))


def test_t3_reminder_sent_at_trigger_time(stack, clock, channel):
    event = make(stack)
    clock.now = START - timedelta(minutes=10)
    assert stack["scheduler"].check_due_reminders() == 1
    assert event.status is EventStatus.NOTIFIED
    assert channel.sent[0][0] == "u1" and "Exam" in channel.sent[0][1]


def test_not_sent_before_trigger(stack, clock, channel):
    make(stack)
    clock.now = START - timedelta(minutes=11)
    assert stack["scheduler"].check_due_reminders() == 0 and channel.sent == []


def test_reminder_sent_only_once(stack, clock):
    make(stack)
    clock.now = START
    assert stack["scheduler"].check_due_reminders() == 1
    assert stack["scheduler"].check_due_reminders() == 0


def test_no_reminder_when_remind_before_unset(stack, clock, channel):
    make(stack, remind=None)
    clock.now = START
    assert stack["scheduler"].check_due_reminders() == 0 and channel.sent == []


def test_t6_cancelled_event_sends_nothing(stack, clock, channel):
    event = make(stack)
    stack["service"].cancel_event("u1", event.event_id)
    clock.now = START
    assert event.status is EventStatus.CANCELLED
    assert stack["scheduler"].check_due_reminders() == 0 and channel.sent == []


def test_deleted_event_sends_nothing(stack, clock, channel):
    event = make(stack)
    stack["service"].delete_event("u1", event.event_id)
    clock.now = START
    assert stack["scheduler"].check_due_reminders() == 0 and channel.sent == []
    assert stack["events"].find_by_id(event.event_id) is None


def test_t7_other_user_cannot_delete_or_cancel(stack):
    event = make(stack)
    with pytest.raises(OwnershipError):
        stack["service"].delete_event("intruder", event.event_id)
    with pytest.raises(OwnershipError):
        stack["service"].cancel_event("intruder", event.event_id)
    assert stack["events"].find_by_id(event.event_id) is not None


def test_unknown_event_raises_not_found(stack):
    with pytest.raises(EventNotFoundError):
        stack["service"].cancel_event("u1", "missing")


def test_t10_cancel_twice_is_invalid_transition(stack):
    event = make(stack)
    stack["service"].cancel_event("u1", event.event_id)
    with pytest.raises(InvalidStateTransitionError, match="allowed from"):
        stack["service"].cancel_event("u1", event.event_id)


def test_t9_failed_delivery_is_retried_next_tick(stack, clock):
    failing = FakeChannel(ok=False)
    stack["notifier"]._channels = [failing]
    event = make(stack)
    clock.now = START
    assert stack["scheduler"].check_due_reminders() == 0
    assert event.status is EventStatus.SCHEDULED          # not marked notified
    failing.ok = True
    assert stack["scheduler"].check_due_reminders() == 1  # retried


def test_fallback_to_second_channel_when_first_raises(stack, clock):
    good = FakeChannel()
    stack["notifier"]._channels = [FakeChannel(raises=True), good]
    make(stack)
    clock.now = START
    assert stack["scheduler"].check_due_reminders() == 1 and len(good.sent) == 1


def test_many_reminders_only_due_ones_fire(stack, clock):
    for i in range(50):
        stack["service"].create_event("u1", EventDTO(f"E{i}", START + timedelta(minutes=i),
                                                     remind_before=10))
    clock.now = START - timedelta(minutes=10) + timedelta(minutes=9)  # first 10 are due
    assert stack["scheduler"].check_due_reminders() == 10


def test_rebuild_index_restores_pending(stack, clock):
    make(stack)
    stack["scheduler"]._heap.clear()               # simulate process restart
    stack["scheduler"].rebuild_index()
    clock.now = START
    assert stack["scheduler"].check_due_reminders() == 1


def test_notification_service_requires_channel(stack):
    with pytest.raises(NotificationConfigError):
        NotificationService([], stack["events"])
    with pytest.raises(NotificationConfigError):
        NotificationService(None, stack["events"])


def test_empty_scheduler_tick_is_safe(stack):
    assert stack["scheduler"].check_due_reminders() == 0
