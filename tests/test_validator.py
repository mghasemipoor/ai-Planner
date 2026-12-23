from datetime import date

import pytest

from models.task import Task
from models.session import Session
from models.availability import Availability, WeekDay
from scheduler.validator import validate_schedule


START_DATE = date(2026, 12, 19)


@pytest.fixture
def task():
    return Task(
        title="مطالعه هوش مصنوعی",
        deadline=date(2026, 12, 25),
        estimated_minutes=120,
        id="task_1"
    )


@pytest.fixture
def availability():
    return Availability(
        weekly_schedule={
            day: 180 for day in WeekDay
        },
        date_exceptions={}
    )


# 1. برنامه معتبر
def test_valid_schedule(task, availability):

    sessions = [
        Session(
            task_id=task.id,
            session_date=START_DATE,
            duration_minutes=120
        )
    ]

    result = validate_schedule(
        tasks=[task],
        sessions=sessions,
        availability=availability,
        start_date=START_DATE
    )

    assert result.is_valid
    assert result.errors == []
    assert result.warnings == []


# 2. تجاوز از ظرفیت روزانه
def test_daily_capacity_exceeded(task, availability):

    availability.date_exceptions[START_DATE] = 60

    sessions = [
        Session(task.id, START_DATE, 120)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "capacity" in error
        for error in result.errors
    )


# 3. عبور از ددلاین
def test_deadline_exceeded(task, availability):

    sessions = [
        Session(
            task.id,
            date(2026, 12, 26),
            120
        )
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Deadline exceeded" in error
        for error in result.errors
    )


# 4. تقسیم فعالیت تقسیم‌ناپذیر
def test_indivisible_task_split(task, availability):

    task.indivisible = True

    sessions = [
        Session(task.id, START_DATE, 60),
        Session(task.id, date(2026, 12, 20), 60)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Indivisible task split" in error
        for error in result.errors
    )


# 5. تخصیص ناقص فعالیت تقسیم‌ناپذیر
def test_incomplete_indivisible_task(task, availability):

    task.indivisible = True

    sessions = [
        Session(task.id, START_DATE, 60)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Incomplete indivisible task" in error
        for error in result.errors
    )


# 6. جلسه کوتاه‌تر از حداقل زمان
def test_session_too_short(task, availability):

    sessions = [
        Session(task.id, START_DATE, 15)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Session too short" in error
        for error in result.errors
    )


# 7. تخصیص زمان به فعالیت تکمیل‌شده
def test_completed_task_has_session(task, availability):

    task.complete_minutes(120)

    sessions = [
        Session(task.id, START_DATE, 60)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Completed task has a session" in error
        for error in result.errors
    )


# 8. تخصیص بیش از زمان باقی‌مانده
def test_excessive_allocation(task, availability):

    sessions = [
        Session(task.id, START_DATE, 150)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Too much time allocated" in error
        for error in result.errors
    )


# 9. گزارش صحیح زمان تخصیص‌نیافته
def test_correct_unscheduled_minutes(task, availability):

    sessions = [
        Session(task.id, START_DATE, 60)
    ]

    result = validate_schedule(
        tasks=[task],
        sessions=sessions,
        availability=availability,
        start_date=START_DATE,
        unscheduled_minutes={task.id: 60}
    )

    assert result.is_valid
    assert len(result.warnings) == 1


# 10. گزارش اشتباه زمان تخصیص‌نیافته
def test_incorrect_unscheduled_minutes(task, availability):

    sessions = [
        Session(task.id, START_DATE, 60)
    ]

    result = validate_schedule(
        tasks=[task],
        sessions=sessions,
        availability=availability,
        start_date=START_DATE,
        unscheduled_minutes={task.id: 30}
    )

    assert not result.is_valid

    assert any(
        "Unscheduled time mismatch" in error
        for error in result.errors
    )


# 11. رعایت استثنای ظرفیت روزانه
def test_availability_exception(task, availability):

    availability.date_exceptions[START_DATE] = 0

    sessions = [
        Session(task.id, START_DATE, 120)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "capacity" in error
        for error in result.errors
    )


# 12. جلسه قبل از شروع برنامه
def test_session_before_start_date(task, availability):

    sessions = [
        Session(
            task.id,
            date(2026, 12, 18),
            120
        )
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Session before start date" in error
        for error in result.errors
    )


# 13. جلسه متعلق به فعالیت ناشناخته
def test_unknown_task(task, availability):

    sessions = [
        Session("unknown_task", START_DATE, 60)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert not result.is_valid

    assert any(
        "Task not found" in error
        for error in result.errors
    )


# 14. برنامه معتبر با فعالیت تقسیم‌ناپذیر
def test_valid_indivisible_task(task, availability):

    task.indivisible = True

    sessions = [
        Session(task.id, START_DATE, 120)
    ]

    result = validate_schedule(
        [task], sessions, availability, START_DATE
    )

    assert result.is_valid
    assert result.errors == []
    assert result.warnings == []