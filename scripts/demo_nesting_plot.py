"""Run the nesting engine on a sample offcut and save the layout as an image.

Usage (from the repository root):
    python scripts/demo_nesting_plot.py

Writes docs/screenshots/nesting_run.png, the image at the top of the README.
Needs matplotlib in addition to the backend requirements.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "backend"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Polygon

from app.geometry.validators import LayoutValidator
from app.nesting.optimizer import NestingOptimizerEngine

PARTS = [
    {"id": "bracket", "name": "L-bracket", "quantity": 8, "width_mm": 160, "height_mm": 120,
     "geometry": {"outer": [[0, 0], [160, 0], [160, 40], [40, 40], [40, 120], [0, 120]]},
     "allowed_rotation": [0, 90, 180, 270]},
    {"id": "plate", "name": "Plate", "quantity": 8, "width_mm": 120, "height_mm": 90,
     "geometry": {"outer": [[0, 0], [120, 0], [120, 90], [0, 90]]},
     "allowed_rotation": [0, 90]},
    {"id": "tri", "name": "Gusset", "quantity": 10, "width_mm": 100, "height_mm": 100,
     "geometry": {"outer": [[0, 0], [100, 0], [0, 100]]},
     "allowed_rotation": [0, 90, 180, 270]},
]
SHEET = [[0, 0], [1000, 0], [1000, 500], [620, 500], [620, 700], [0, 700]]  # L-shaped offcut, mm
HOLES = [[[700, 120], [820, 120], [820, 260], [700, 260]],
         [[200, 520], [300, 520], [300, 620], [200, 620]]]
COLOURS = {"bracket": "#0ea5e9", "plate": "#22c55e", "tri": "#f59e0b"}


def main():
    result = NestingOptimizerEngine().run_optimization(1000, 700, SHEET, HOLES, PARTS, time_limit_sec=8)

    fig, ax = plt.subplots(figsize=(10, 7.2), dpi=130)
    ax.add_patch(Polygon(SHEET, closed=True, fc="#e2e8f0", ec="#334155", lw=2))
    for hole in HOLES:
        ax.add_patch(Polygon(hole, closed=True, fc="white", ec="#ef4444", lw=1.5, hatch="//"))
    for item in result["layout_geometry"]:
        _, placed = LayoutValidator.get_transformed_polygon(item["geometry"], item["x"], item["y"], item["rotation"], 0, 0)
        ax.add_patch(Polygon(list(placed.exterior.coords), closed=True,
                             fc=COLOURS[item["part_id"]], ec="#0f172a", lw=0.8, alpha=0.92))

    ax.set_xlim(-20, 1020)
    ax.set_ylim(-20, 720)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_xlabel("mm")
    ax.set_ylabel("mm")
    ax.set_title(f"LaserNest AI: {result['parts_placed']} of {result['parts_requested']} parts placed on an "
                 f"L-shaped offcut with two keep-out holes (sheet utilization {result['utilization_percent']}%)",
                 fontsize=10)
    ax.legend(handles=[Patch(fc=c, ec="#0f172a", label=l) for l, c in
                       [("L-bracket", "#0ea5e9"), ("Plate", "#22c55e"), ("Gusset", "#f59e0b")]]
              + [Patch(fc="white", ec="#ef4444", hatch="//", label="Hole / keep-out")],
              loc="lower right", fontsize=8)
    plt.tight_layout()
    out = os.path.join(ROOT, "docs", "screenshots", "nesting_run.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    plt.savefig(out)
    print(f"saved {out}: {result['parts_placed']}/{result['parts_requested']} parts, "
          f"{result['utilization_percent']}% utilization")


if __name__ == "__main__":
    main()
