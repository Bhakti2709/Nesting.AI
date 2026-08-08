import math
from shapely.geometry import Polygon, MultiPolygon
from shapely.affinity import rotate, translate
from typing import List, Dict, Any, Tuple

class LayoutValidator:
    """
    Strict Geometric Validator for Nesting Layouts.
    Guarantees 100% collision-free layouts respecting sheet boundaries, cutouts, kerf, and part spacing.
    """
    @staticmethod
    def get_transformed_polygon(part_geometry: Dict[str, Any], x: float, y: float, rotation_deg: float, kerf_mm: float = 0.2, spacing_mm: float = 1.0) -> Polygon:
        outer_pts = part_geometry.get("outer", [])
        if not outer_pts or len(outer_pts) < 3:
            raise ValueError("Part geometry must contain at least 3 points.")

        poly = Polygon(outer_pts)
        if not poly.is_valid:
            poly = poly.buffer(0)

        # 1. Rotate around origin (0,0)
        rotated_poly = rotate(poly, rotation_deg, origin=(0, 0))

        # 2. Translate to (x, y)
        translated_poly = translate(rotated_poly, xoff=x, yoff=y)

        # 3. Buffer for kerf + spacing (safety margin)
        buffer_amount = (kerf_mm / 2.0) + (spacing_mm / 2.0)
        if buffer_amount > 0:
            buffered_poly = translated_poly.buffer(buffer_amount)
        else:
            buffered_poly = translated_poly

        return buffered_poly, translated_poly

    @staticmethod
    def is_placement_valid(
        candidate_poly: Polygon,
        placed_polygons: List[Polygon],
        usable_sheet_poly: Polygon,
        obstacles: List[Polygon] = None
    ) -> bool:
        # 1. Containment check inside sheet
        if not usable_sheet_poly.contains(candidate_poly):
            # Check if candidate overlaps boundary
            if not candidate_poly.within(usable_sheet_poly):
                return False

        # 2. Obstacle check (holes/cutouts)
        if obstacles:
            for obs in obstacles:
                if candidate_poly.intersects(obs):
                    return False

        # 3. Overlap check with already placed parts
        for placed in placed_polygons:
            if candidate_poly.intersects(placed):
                return False

        return True
