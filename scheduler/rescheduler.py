from datetime import date

from models.task import Task
from models.session import Session
from models.availability import Availability

from scheduler.genetic import run_genetic_algorithm
from scheduler.decoder import decode
from scheduler.validator import validate_schedule


def reschedule(
    tasks: list[Task],
    availability: Availability,
    start_date: date,
    previous_sessions: list[Session],
):

    active_tasks = [
        task
        for task in tasks
        if not task.is_completed
    ]

    best_chromosome, best_fitness = run_genetic_algorithm(
        tasks=active_tasks,
        availability=availability,
        start_date=start_date,
        population_size=50,
        generations=20,
        elite_count=2,
        tournament_size=3,
        mutation_rate=0.1,
        previous_sessions=previous_sessions,
    )

    result = decode(
        chromosome=best_chromosome,
        tasks=active_tasks,
        availability=availability,
        start_date=start_date,
        previous_sessions=previous_sessions,
    )

    validation = validate_schedule(
        tasks=active_tasks,
        sessions=result.sessions,
        availability=availability,
        start_date=start_date,
        unscheduled_minutes=result.unscheduled_minutes,
        previous_sessions=previous_sessions,
    )

    return result, validation, best_fitness