from dataclasses import dataclass
from typing import Hashable
import random


@dataclass
class Chromosome:
    genes: list[Hashable]

    @classmethod
    def random(
        cls,
        task_ids: list[Hashable],
    ) -> "Chromosome":

        genes = task_ids.copy()

        random.shuffle(genes)

        return cls(genes=genes)

    def copy(self) -> "Chromosome":

        return Chromosome(
            genes=self.genes.copy()
        )