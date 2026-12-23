import random

from scheduler.chromosome import Chromosome


def tournament_selection(
    evaluated_population: list[tuple[Chromosome, float]],
    tournament_size: int = 3,
) -> Chromosome:

    if not evaluated_population:
        raise ValueError("Population cannot be empty")

    if tournament_size < 1:
        raise ValueError("Tournament size must be positive")

    if tournament_size > len(evaluated_population):
        raise ValueError("Tournament size exceeds population size")

    competitors = random.sample(
        evaluated_population,
        tournament_size
    )

    winner = min(
        competitors,
        key=lambda item: item[1]
    )

    return winner[0].copy()