import sys
import os
sys.path.append(os.path.abspath("./backend"))

from app.nesting.optimizer import NestingOptimizerEngine

def test_nesting_optimizer_execution():
    engine = NestingOptimizerEngine()

    sheet_width = 1000.0
    sheet_height = 1000.0
    sheet_polygon = [[0, 0], [1000, 0], [1000, 1000], [0, 1000]]
    sheet_holes = []

    parts = [
        {
            "id": "part1",
            "name": "Square Part",
            "quantity": 4,
            "geometry": {"outer": [[0, 0], [150, 0], [150, 150], [0, 150]]},
            "width_mm": 150,
            "height_mm": 150,
            "area_mm2": 22500,
            "allowed_rotation": [0, 90]
        }
    ]

    res = engine.run_optimization(
        sheet_width=sheet_width,
        sheet_height=sheet_height,
        sheet_polygon=sheet_polygon,
        sheet_holes=sheet_holes,
        parts_list=parts,
        objective="MINIMIZE_WASTE",
        time_limit_sec=5
    )

    assert res["parts_placed"] > 0
    assert res["utilization_percent"] > 0.0
    assert res["scrap_percent"] < 100.0
    assert len(res["layout_geometry"]) == res["parts_placed"]
