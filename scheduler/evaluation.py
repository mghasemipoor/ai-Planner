from datetime import date

from models.task import Task
from models.session import Session
from models.availability import Availability

from scheduler.chromosome import Chromosome
from scheduler.fitness import calculate_fitness


def evaluate_population(
    population: list[Chromosome],
    tasks: list[Task],
    availability: Availability,
    start_date: date,
    previous_sessions: list[Session] | None = None,
) -> list[tuple[Chromosome, float]]:

    evaluated_population = []

    for chromosome in population:

        fitness = calculate_fitness(
            chromosome=chromosome,
            tasks=tasks,
            availability=availability,
            start_date=start_date,
            previous_sessions=previous_sessions,
        )

        evaluated_population.append(
            (chromosome, fitness)
        )

    evaluated_population.sort(
        key=lambda item: item[1]
    )

    return evaluated_population