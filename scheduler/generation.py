from scheduler.chromosome import Chromosome
from scheduler.selection import tournament_selection
from scheduler.crossover import order_crossover
from scheduler.mutation import swap_mutation
from scheduler.elitism import select_elites


def create_next_generation(
    evaluated_population: list[tuple[Chromosome, float]],
    elite_count: int = 2,
    tournament_size: int = 3,
    mutation_rate: float = 0.1,
) -> list[Chromosome]:

    if not evaluated_population:
        raise ValueError("Population cannot be empty")

    population_size = len(evaluated_population)

    next_generation = select_elites(
        evaluated_population,
        elite_count=elite_count,
    )

    while len(next_generation) < population_size:

        parent1 = tournament_selection(
            evaluated_population,
            tournament_size=tournament_size,
        )

        parent2 = tournament_selection(
            evaluated_population,
            tournament_size=tournament_size,
        )

        child = order_crossover(parent1, parent2)

        child = swap_mutation(
            child,
            mutation_rate=mutation_rate,
        )

        next_generation.append(child)

    return next_generation