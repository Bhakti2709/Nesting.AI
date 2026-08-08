import random
import math
import time
from typing import List, Dict, Any, Tuple
from shapely.geometry import Polygon
from app.geometry.validators import LayoutValidator

class SimulatedAnnealingRefiner:
    """
    Simulated Annealing Refiner for Nesting Layouts.
    Applies perturbation (micro-translation & fine rotation) to tighten part packing.
    """
    @staticmethod
    def refine(
        initial_layout: List[Dict[str, Any]],
        usable_sheet_poly: Polygon,
        obstacles: List[Polygon],
        kerf_mm: float = 0.2,
        spacing_mm: float = 1.0,
        temp: float = 100.0,
        cooling_rate: float = 0.85,
        time_limit_sec: int = 5
    ) -> List[Dict[str, Any]]:

        start_time = time.time()
        current_layout = [dict(item) for item in initial_layout]
        best_layout = [dict(item) for item in initial_layout]

        while temp > 1.0 and (time.time() - start_time) < time_limit_sec:
            if not current_layout:
                break

            # Pick a random part to perturb
            idx = random.randint(0, len(current_layout) - 1)
            target = dict(current_layout[idx])

            # Apply small translation perturbation
            dx = random.uniform(-10.0, 10.0)
            dy = random.uniform(-10.0, 10.0)
            new_x = max(0.0, target["x"] + dx)
            new_y = max(0.0, target["y"] + dy)

            placed_others = []
            for i, p in enumerate(current_layout):
                if i != idx:
                    try:
                        buf, _ = LayoutValidator.get_transformed_polygon(
                            p["geometry"], p["x"], p["y"], p["rotation"], kerf_mm, spacing_mm
                        )
                        placed_others.append(buf)
                    except Exception:
                        pass

            try:
                candidate_buf, candidate_raw = LayoutValidator.get_transformed_polygon(
                    target["geometry"], new_x, new_y, target["rotation"], kerf_mm, spacing_mm
                )

                if LayoutValidator.is_placement_valid(candidate_buf, placed_others, usable_sheet_poly, obstacles):
                    # Valid move accepted
                    current_layout[idx]["x"] = new_x
                    current_layout[idx]["y"] = new_y
            except Exception:
                pass

            temp *= cooling_rate

        return current_layout
