import ezdxf
import os
import math
from typing import List, Dict, Any

class DXFExporter:
    """
    Exports a completed nesting layout into a production-ready industrial DXF file.
    Creates structured layers: SHEET, PARTS, CUT, REFERENCE.
    """
    @staticmethod
    def export_nest_layout(sheet_width: float, sheet_height: float, layout_geometry: List[Dict[str, Any]], output_path: str) -> str:
        doc = ezdxf.new("R2010")
        msp = doc.modelspace()

        # Define Layers
        doc.layers.add(name="SHEET", color=1)      # Red
        doc.layers.add(name="PARTS", color=3)      # Green
        doc.layers.add(name="CUT", color=5)        # Blue
        doc.layers.add(name="REFERENCE", color=7)  # White/Black

        # 1. Draw Outer Sheet Rectangle
        sheet_pts = [(0, 0), (sheet_width, 0), (sheet_width, sheet_height), (0, sheet_height), (0, 0)]
        msp.add_lwpolyline(sheet_pts, dxfattribs={"layer": "SHEET"})

        # 2. Draw Placed Parts
        for item in layout_geometry:
            x_pos = item.get("x", 0.0)
            y_pos = item.get("y", 0.0)
            rot_deg = item.get("rotation", 0.0)
            rot_rad = math.radians(rot_deg)

            outer_pts = item.get("geometry", {}).get("outer", [])
            if not outer_pts:
                continue

            transformed_pts = []
            for pt in outer_pts:
                px, py = pt[0], pt[1]
                # Rotate
                rx = px * math.cos(rot_rad) - py * math.sin(rot_rad)
                ry = px * math.sin(rot_rad) + py * math.cos(rot_rad)
                # Translate
                tx = rx + x_pos
                ty = ry + y_pos
                transformed_pts.append((tx, ty))

            # Close polyline loop if needed
            if transformed_pts and transformed_pts[0] != transformed_pts[-1]:
                transformed_pts.append(transformed_pts[0])

            msp.add_lwpolyline(transformed_pts, dxfattribs={"layer": "PARTS"})

            # Text label for part name/id
            part_name = item.get("part_name", item.get("part_id", "PART"))
            msp.add_text(
                f"{part_name} ({rot_deg}°)",
                dxfattribs={"layer": "REFERENCE", "height": 10.0}
            ).set_placement((x_pos + 5, y_pos + 5))

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        doc.saveas(output_path)
        return output_path
