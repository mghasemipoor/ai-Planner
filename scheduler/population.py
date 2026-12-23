from typing import Hashable

from scheduler.chromosome import Chromosome


def create_population(
    task_ids: list[Hashable],
    population_size: int = 50,
) -> list[Chromosome]:

    if population_size <= 0:
        raise ValueError("Population size must be positive")

    population = []

    for _ in range(population_size):

        chromosome = Chromosome.random(task_ids)

        population.append(chromosome)

    return population