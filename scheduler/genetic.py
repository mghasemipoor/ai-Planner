from datetime import date

from models.task import Task
from models.session import Session
from models.availability import Availability

from scheduler.population import create_population
from scheduler.evaluation import evaluate_population
from scheduler.generation import create_next_generation
from scheduler.chromosome import Chromosome


def run_genetic_algorithm(
    tasks: list[Task],
    availability: Availability,
    start_date: date,
    population_size: int = 50,
    generations: int = 100,
    elite_count: int = 2,
    tournament_size: int = 3,
    mutation_rate: float = 0.1,
    previous_sessions: list[Session] | None = None,
) -> tuple[Chromosome, float]:

    if generations < 1:
        raise ValueError("Generations must be positive")

    if population_size < 1:
        raise ValueError("Population size must be positive")

    if not 1 <= tournament_size <= population_size:
        raise ValueError("Invalid tournament size")

    if not 1 <= elite_count <= population_size:
        raise ValueError("Invalid elite count")

    task_ids = [
        task.id
        for task in tasks
        if not task.is_completed
    ]

    population = create_population(
        task_ids=task_ids,
        population_size=population_size,
    )

    evaluated_population = evaluate_population(
        population=population,
        tasks=tasks,
        availability=availability,
        start_date=start_date,
        previous_sessions=previous_sessions,
    )

    for generation in range(1, generations + 1):

        best_fitness = evaluated_population[0][1]

        print(
            f"Generation {generation}"
            f" | Best Fitness: {best_fitness:.3f}"
        )

        if generation == generations:
            break

        population = create_next_generation(
            evaluated_population=evaluated_population,
            elite_count=elite_count,
            tournament_size=tournament_size,
            mutation_rate=mutation_rate,
        )

        evaluated_population = evaluate_population(
            population=population,
            tasks=tasks,
            availability=availability,
            start_date=start_date,
            previous_sessions=previous_sessions,
        )

    best_chromosome, best_fitness = evaluated_population[0]

    return best_chromosome.copy(), best_fitness