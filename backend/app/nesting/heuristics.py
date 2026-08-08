import math
from typing import List, Dict, Any, Tuple
from shapely.geometry import Polygon
from app.geometry.validators import LayoutValidator

class HeuristicNester:
    """
    Bottom-Left-Fill (BLF) Heuristic Placement Engine.
    Generates deterministic initial valid layout.
    """
    @staticmethod
    def pack_parts(
        sheet_width: float,
        sheet_height: float,
        usable_sheet_poly: Polygon,
        obstacles: List[Polygon],
        part_items: List[Dict[str, Any]],
        kerf_mm: float = 0.2,
        spacing_mm: float = 1.0,
        step_mm: float = 10.0
    ) -> Tuple[List[Dict[str, Any]], float]:
        
        placed_items = []
        placed_polygons = []
        total_parts_area = 0.0

        for item in part_items:
            part_id = item["part_id"]
            part_name = item.get("part_name", part_id)
            geom = item["geometry"]
            rotations = item.get("allowed_rotation", [0, 90, 180, 270])

            is_placed = False

            # Grid search for Bottom-Left position
            for y in range(0, int(sheet_height), int(step_mm)):
                if is_placed:
                    break
                for x in range(0, int(sheet_width), int(step_mm)):
                    if is_placed:
                        break

                    for rot in rotations:
                        try:
                            buf_poly, raw_poly = LayoutValidator.get_transformed_polygon(
                                geom, float(x), float(y), float(rot), kerf_mm, spacing_mm
                            )

                            if LayoutValidator.is_placement_valid(buf_poly, placed_polygons, usable_sheet_poly, obstacles):
                                placed_polygons.append(buf_poly)
                                placed_items.append({
                                    "part_id": part_id,
                                    "part_name": part_name,
                                    "x": float(x),
                                    "y": float(y),
                                    "rotation": float(rot),
                                    "geometry": geom,
                                    "area_mm2": float(raw_poly.area)
                                })
                                total_parts_area += float(raw_poly.area)
                                is_placed = True
                                break
                        except Exception:
                            continue

        return placed_items, total_parts_area
