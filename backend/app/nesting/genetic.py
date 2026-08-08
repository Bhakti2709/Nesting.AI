import random
import time
from typing import List, Dict, Any, Tuple
from shapely.geometry import Polygon
from app.nesting.heuristics import HeuristicNester

class GeneticNester:
    """
    Genetic Algorithm Nesting Optimizer.
    Evolves part placement ordering and rotation angles to maximize sheet utilization.
    """
    def __init__(self, population_size: int = 15, generations: int = 10, time_limit_sec: int = 15):
        self.pop_size = population_size
        self.generations = generations
        self.time_limit = time_limit_sec

    def optimize(
        self,
        sheet_width: float,
        sheet_height: float,
        usable_sheet_poly: Polygon,
        obstacles: List[Polygon],
        part_items: List[Dict[str, Any]],
        kerf_mm: float = 0.2,
        spacing_mm: float = 1.0
    ) -> Tuple[List[Dict[str, Any]], float, int]:

        start_time = time.time()
        best_layout = []
        best_area = 0.0
        iterations = 0

        # Generate initial population
        population = []
        for _ in range(self.pop_size):
            shuffled = list(part_items)
            random.shuffle(shuffled)
            population.append(shuffled)

        for gen in range(self.generations):
            if (time.time() - start_time) > self.time_limit:
                break

            for individual in population:
                iterations += 1
                layout, area = HeuristicNester.pack_parts(
                    sheet_width, sheet_height, usable_sheet_poly, obstacles, individual, kerf_mm, spacing_mm, step_mm=15.0
                )
                if area > best_area:
                    best_area = area
                    best_layout = layout

            # Evolution: Mutate population
            new_pop = [best_layout] if best_layout else []
            while len(new_pop) < self.pop_size:
                parent = random.choice(population)
                child = list(parent)
                # Mutation: swap 2 parts
                if len(child) > 1:
                    idx1, idx2 = random.sample(range(len(child)), 2)
                    child[idx1], child[idx2] = child[idx2], child[idx1]
                new_pop.append(child)

            population = new_pop

        return best_layout, best_area, iterations
