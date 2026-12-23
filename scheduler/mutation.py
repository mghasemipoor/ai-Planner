import random

from scheduler.chromosome import Chromosome


def swap_mutation(
    chromosome: Chromosome,
    mutation_rate: float = 0.1,
) -> Chromosome:

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1")

    mutant = chromosome.copy()

    if len(mutant.genes) < 2:
        return mutant

    if random.random() < mutation_rate:
        i, j = random.sample(range(len(mutant.genes)), 2)

        mutant.genes[i], mutant.genes[j] = (
            mutant.genes[j],
            mutant.genes[i],
        )

    return mutant