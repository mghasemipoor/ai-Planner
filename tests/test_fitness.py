from datetime import date

import pytest

from models.task import Task
from models.session import Session
from models.availability import Availability, WeekDay

from scheduler.chromosome import Chromosome

from scheduler.fitness import (
    calculate_hard_penalty,
    calculate_unallocated_penalty,
    calculate_balance_penalty,
    calculate_stability_penalty,
    calculate_fitness
)

from scheduler.evaluation import evaluate_population
from scheduler.generation import create_next_generation
from scheduler.genetic import run_genetic_algorithm

from greedy.planner import PlanningResult
from scheduler.validator import validate_schedule


START_DATE = date(2026, 12, 19)
SECOND_DATE = date(2026, 12, 20)


@pytest.fixture
def task():
    return Task(
        id="1",
        title="مطالعه هوش مصنوعی",
        deadline=date(2026, 12, 20),
        estimated_minutes=120
    )


@pytest.fixture
def availability():
    return Availability(
        weekly_schedule={
            day: 120 for day in WeekDay
        },
        date_exceptions={}
    )


# 1. جریمه سخت برنامه معتبر
def test_zero_hard_penalty(task):

    result = PlanningResult(
        sessions=[
            Session(task.id, START_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    capacities = {
        START_DATE: 120
    }

    penalty = calculate_hard_penalty(
        result,
        [task],
        capacities
    )

    assert penalty == 0


# 2. جریمه عبور از ظرفیت
def test_capacity_penalty(task):

    result = PlanningResult(
        sessions=[
            Session(task.id, START_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    capacities = {
        START_DATE: 60
    }

    penalty = calculate_hard_penalty(
        result,
        [task],
        capacities
    )

    assert penalty == 60


# 3. جریمه عبور از Deadline
def test_deadline_penalty(task):

    result = PlanningResult(
        sessions=[
            Session(
                task.id,
                date(2026, 12, 21),
                120
            )
        ],
        unscheduled_minutes={}
    )

    capacities = {
        date(2026, 12, 21): 120
    }

    penalty = calculate_hard_penalty(
        result,
        [task],
        capacities
    )

    assert penalty == 120


# 4. جریمه زمان تخصیص‌نیافته
def test_unallocated_penalty(task):

    result = PlanningResult(
        sessions=[
            Session(task.id, START_DATE, 60)
        ],
        unscheduled_minutes={
            task.id: 60
        }
    )

    assert calculate_unallocated_penalty(result) == 60


# 5. تعادل کامل بار روزانه
def test_balanced_schedule(task):

    result = PlanningResult(
        sessions=[
            Session(task.id, START_DATE, 60),
            Session(task.id, SECOND_DATE, 60)
        ],
        unscheduled_minutes={}
    )

    capacities = {
        START_DATE: 120,
        SECOND_DATE: 120
    }

    penalty = calculate_balance_penalty(
        result,
        capacities
    )

    assert penalty == 0


# 6. عدم تعادل بار روزانه
def test_unbalanced_schedule(task):

    result = PlanningResult(
        sessions=[
            Session(task.id, START_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    capacities = {
        START_DATE: 120,
        SECOND_DATE: 120
    }

    penalty = calculate_balance_penalty(
        result,
        capacities
    )

    assert penalty > 0


# 7. ثبات برنامه بدون تغییر
def test_stability_without_change(task):

    previous = [
        Session(task.id, START_DATE, 120)
    ]

    result = PlanningResult(
        sessions=[
            Session(task.id, START_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    penalty = calculate_stability_penalty(
        result,
        previous,
        [task],
        start_date=START_DATE,
    )

    assert penalty == 0


# 8. تغییر برنامه قبلی
def test_stability_with_change(task):

    previous = [
        Session(task.id, START_DATE, 120)
    ]

    result = PlanningResult(
        sessions=[
            Session(task.id, SECOND_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    penalty = calculate_stability_penalty(
        result,
        previous,
        [task],
        start_date=START_DATE,
    )

    assert penalty == 120
# 9. محاسبه Fitness
def test_calculate_fitness(task, availability):

    chromosome = Chromosome(genes=[task.id])

    fitness = calculate_fitness(
        chromosome=chromosome,
        tasks=[task],
        availability=availability,
        start_date=START_DATE
    )

    assert fitness >= 0


# 10. مرتب‌سازی جمعیت بر اساس Fitness
def test_evaluate_population(task, availability):

    population = [
        Chromosome(genes=[task.id])
        for _ in range(5)
    ]

    evaluated = evaluate_population(
        population=population,
        tasks=[task],
        availability=availability,
        start_date=START_DATE
    )

    fitness_values = [
        fitness for _, fitness in evaluated
    ]

    assert fitness_values == sorted(fitness_values)
    assert len(evaluated) == 5


# 11. حفظ بهترین کروموزوم در نسل بعد
def test_elitism():

    population = [
        (Chromosome(genes=["1", "2"]), 1.0),
        (Chromosome(genes=["2", "1"]), 5.0)
    ]

    next_generation = create_next_generation(
        evaluated_population=population,
        elite_count=1,
        tournament_size=2,
        mutation_rate=0
    )

    assert len(next_generation) == 2
    assert next_generation[0].genes == ["1", "2"]


# 12. اجرای کامل الگوریتم ژنتیک
def test_run_genetic_algorithm(task, availability):

    best, fitness = run_genetic_algorithm(
        tasks=[task],
        availability=availability,
        start_date=START_DATE,
        population_size=10,
        generations=5,
        elite_count=2,
        tournament_size=3,
        mutation_rate=0.1
    )

    assert best.genes == [task.id]
    assert fitness >= 0


# 13. رد کردن تعداد نسل نامعتبر
def test_invalid_generations(task, availability):

    with pytest.raises(ValueError):

        run_genetic_algorithm(
            tasks=[task],
            availability=availability,
            start_date=START_DATE,
            generations=0
        )

from models.session import SessionStatus


def test_stability_ignores_completed_session(task):

    previous = [
        Session(
            task.id,
            START_DATE,
            120,
            status=SessionStatus.COMPLETED,
        )
    ]

    result = PlanningResult(
        sessions=[],
        unscheduled_minutes={}
    )

    penalty = calculate_stability_penalty(
        result, previous, [task], START_DATE
    )

    assert penalty == 0


def test_stability_ignores_not_done_session(task):

    previous = [
        Session(
            task.id,
            START_DATE,
            120,
            status=SessionStatus.NOT_DONE,
        )
    ]

    result = PlanningResult(
        sessions=[
            Session(task.id, SECOND_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    penalty = calculate_stability_penalty(
        result, previous, [task], START_DATE
    )

    assert penalty == 0


def test_stability_ignores_past_unknown_session(task):

    previous = [
        Session(task.id, START_DATE, 120)
    ]

    result = PlanningResult(
        sessions=[
            Session(task.id, SECOND_DATE, 120)
        ],
        unscheduled_minutes={}
    )

    penalty = calculate_stability_penalty(
        result, previous, [task], SECOND_DATE
    )

    assert penalty == 0

# 14. تاثیر جلسه انجام‌شده بر Fitness
def test_fitness_completed_session_consumes_capacity(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id="old",
            session_date=START_DATE,
            duration_minutes=60,
            status=SessionStatus.COMPLETED,
        )
    ]

    fitness = calculate_fitness(
        chromosome=Chromosome(genes=[task.id]),
        tasks=[task],
        availability=availability,
        start_date=START_DATE,
        previous_sessions=previous,
    )

    assert fitness == 6000

# 15. جلسه انجام‌نشده ظرفیت مصرف نمی‌کند
def test_fitness_not_done_session(task, availability):

    task.deadline = START_DATE

    previous = [
        Session(
            task_id=task.id,
            session_date=START_DATE,
            duration_minutes=60,
            status=SessionStatus.NOT_DONE,
        )
    ]

    fitness = calculate_fitness(
        chromosome=Chromosome(genes=[task.id]),
        tasks=[task],
        availability=availability,
        start_date=START_DATE,
        previous_sessions=previous,
    )

    assert fitness == 0