import sys
import os
sys.path.append(os.path.abspath("./backend"))

from shapely.geometry import Polygon
from app.geometry.validators import LayoutValidator

def test_polygon_validation():
    sheet_poly = Polygon([[0, 0], [1000, 0], [1000, 1000], [0, 1000]])
    part_geom = {"outer": [[0, 0], [100, 0], [100, 100], [0, 100]]}

    buf1, raw1 = LayoutValidator.get_transformed_polygon(part_geom, 50, 50, 0, kerf_mm=0.2, spacing_mm=1.0)
    buf2, raw2 = LayoutValidator.get_transformed_polygon(part_geom, 200, 50, 0, kerf_mm=0.2, spacing_mm=1.0)

    # 1. Containment test
    assert LayoutValidator.is_placement_valid(buf1, [], sheet_poly, []) is True

    # 2. Non-overlapping test for separate positions
    assert LayoutValidator.is_placement_valid(buf2, [buf1], sheet_poly, []) is True

    # 3. Overlap collision test for overlapping position
    buf_overlap, _ = LayoutValidator.get_transformed_polygon(part_geom, 80, 50, 0, kerf_mm=0.2, spacing_mm=1.0)
    assert LayoutValidator.is_placement_valid(buf_overlap, [buf1], sheet_poly, []) is False
