from datetime import date

import pytest

from models.task import Task
from models.availability import Availability, WeekDay

from scheduler.chromosome import Chromosome
from scheduler.decoder import decode
from scheduler.validator import validate_schedule

from datetime import timedelta
from models.session import Session, SessionStatus
START_DATE = date(2026, 12, 19)


@pytest.fixture
def task():
    return Task(
        id="1",
        title="مطالعه هوش مصنوعی",
        deadline=date(2026, 12, 21),
        estimated_minutes=120
    )


@pytest.fixture
def availability():
    return Availability(
        weekly_schedule={
            day: 90 for day in WeekDay
        },
        date_exceptions={}
    )


# 1. زمان‌بندی کامل فعالیت
def test_decode_valid_task(task, availability):

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    assert sum(
        s.duration_minutes for s in result.sessions
    ) == 120

    assert result.unscheduled_minutes == {}

    validation = validate_schedule(
        tasks=[task],
        sessions=result.sessions,
        availability=availability,
        start_date=START_DATE,
        unscheduled_minutes=result.unscheduled_minutes
    )

    assert validation.is_valid


# 2. فعالیت تقسیم‌ناپذیر با ظرفیت ناکافی
def test_indivisible_task_without_capacity(task, availability):

    task.indivisible = True

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    assert result.sessions == []

    assert result.unscheduled_minutes[task.id] == 120


# 3. فعالیت تقسیم‌ناپذیر با ظرفیت کافی
def test_indivisible_task_with_capacity(task, availability):

    task.indivisible = True

    availability.date_exceptions[START_DATE] = 150

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    assert len(result.sessions) == 1
    assert result.sessions[0].duration_minutes == 120
    assert result.unscheduled_minutes == {}


# 4. جلوگیری از زمان‌بندی بعد از Deadline
def test_no_scheduling_after_deadline(task, availability):

    task.deadline = START_DATE
    task.remaining_minutes = 120

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    assert all(
        s.session_date <= task.deadline
        for s in result.sessions
    )

    assert result.unscheduled_minutes[task.id] == 30


# 5. رعایت ظرفیت روزانه
def test_daily_capacity(task, availability):

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    daily_used = {}

    for session in result.sessions:

        day = session.session_date

        daily_used[day] = (
            daily_used.get(day, 0)
            + session.duration_minutes
        )

    for day, used in daily_used.items():

        assert used <= availability.get_capacity(day)


# 6. فعالیت تکمیل‌شده
def test_completed_task(task, availability):

    task.complete_minutes(120)

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    assert result.sessions == []
    assert result.unscheduled_minutes == {}


# 7. نبود فعالیت
def test_empty_tasks(availability):

    chromosome = Chromosome(genes=[])

    result = decode(
        chromosome,
        [],
        availability,
        START_DATE
    )

    assert result.sessions == []
    assert result.unscheduled_minutes == {}


# 8. رعایت حداقل مدت جلسه
def test_minimum_session_duration(task, availability):

    task.estimated_minutes = 100
    task.remaining_minutes = 100

    chromosome = Chromosome(genes=[task.id])

    result = decode(
        chromosome,
        [task],
        availability,
        START_DATE
    )

    assert sum(
        s.duration_minutes for s in result.sessions
    ) == 100

    assert all(
        s.duration_minutes >= task.min_session_minutes
        for s in result.sessions
    )

# 9. کسر ظرفیت جلسات انجام‌شده
def test_completed_session_consumes_capacity(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id="old",
            session_date=START_DATE,
            duration_minutes=60,
            status=SessionStatus.COMPLETED
        )
    ]

    result = decode(
        Chromosome(genes=[task.id]),
        [task],
        availability,
        START_DATE,
        previous_sessions=previous
    )

    assert sum(
        s.duration_minutes for s in result.sessions
    ) == 30

    assert result.unscheduled_minutes[task.id] == 90


# 10. جلسه انجام‌نشده ظرفیت مصرف نمی‌کند
def test_not_done_session_does_not_consume_capacity(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id=task.id,
            session_date=START_DATE,
            duration_minutes=60,
            status=SessionStatus.NOT_DONE
        )
    ]

    result = decode(
        Chromosome(genes=[task.id]),
        [task],
        availability,
        START_DATE,
        previous_sessions=previous
    )

    assert sum(
        s.duration_minutes for s in result.sessions
    ) == 90


# 11. جلسه نامشخص ظرفیت مصرف نمی‌کند
def test_unknown_session_does_not_consume_capacity(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id=task.id,
            session_date=START_DATE,
            duration_minutes=60,
            status=SessionStatus.UNKNOWN
        )
    ]

    result = decode(
        Chromosome(genes=[task.id]),
        [task],
        availability,
        START_DATE,
        previous_sessions=previous
    )

    assert sum(
        s.duration_minutes for s in result.sessions
    ) == 90


# 12. ظرفیت روز کاملاً مصرف شده
def test_fully_consumed_capacity(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id="old",
            session_date=START_DATE,
            duration_minutes=90,
            status=SessionStatus.COMPLETED
        )
    ]

    result = decode(
        Chromosome(genes=[task.id]),
        [task],
        availability,
        START_DATE,
        previous_sessions=previous
    )

    assert result.sessions == []
    assert result.unscheduled_minutes[task.id] == 120


# 13. جلسه انجام‌شده در روز گذشته
def test_past_completed_session_does_not_consume_capacity(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id="old",
            session_date=START_DATE - timedelta(days=1),
            duration_minutes=90,
            status=SessionStatus.COMPLETED
        )
    ]

    result = decode(
        Chromosome(genes=[task.id]),
        [task],
        availability,
        START_DATE,
        previous_sessions=previous
    )

    assert sum(
        s.duration_minutes for s in result.sessions
    ) == 90