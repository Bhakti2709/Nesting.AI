from shapely.geometry import Polygon, MultiPolygon
from typing import List, Dict, Any

class RemnantDetector:
    """
    Computes usable polygon geometry for full or partially used sheet metal (remnants).
    Subtracts cutouts/holes from outer boundary.
    """
    @staticmethod
    def compute_usable_region(sheet_polygon: List[List[float]], holes: List[List[List[float]]] = None) -> Dict[str, Any]:
        outer_poly = Polygon(sheet_polygon)
        if not outer_poly.is_valid:
            outer_poly = outer_poly.buffer(0)

        usable_geom = outer_poly

        if holes:
            for h in holes:
                if len(h) >= 3:
                    try:
                        h_poly = Polygon(h)
                        if not h_poly.is_valid:
                            h_poly = h_poly.buffer(0)
                        usable_geom = usable_geom.difference(h_poly)
                    except Exception:
                        pass

        total_area = outer_poly.area
        usable_area = usable_geom.area

        return {
            "outer_poly": outer_poly,
            "usable_geometry": usable_geom,
            "total_area_mm2": float(total_area),
            "usable_area_mm2": float(usable_area),
            "obstacle_count": len(holes) if holes else 0
        }
