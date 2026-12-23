from scheduler.chromosome import Chromosome


def select_elites(
    evaluated_population: list[tuple[Chromosome, float]],
    elite_count: int = 2,
) -> list[Chromosome]:

    if elite_count < 0:
        raise ValueError("Elite count cannot be negative")

    if elite_count > len(evaluated_population):
        raise ValueError("Elite count exceeds population size")

    sorted_population = sorted(
        evaluated_population,
        key=lambda item: item[1],
    )

    elites = [
        chromosome.copy()
        for chromosome, fitness in sorted_population[:elite_count]
    ]

    return elites