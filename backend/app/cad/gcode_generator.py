import math
import os
from typing import List, Dict, Any

class GCodeGenerator:
    """
    Industrial Laser Cutter CNC G-code Postprocessor.
    Translates nested 2D part geometries into standard G-code (G00 Rapid Move, G01 Cutting Feed, M03 Laser On, M05 Laser Off).
    """
    @staticmethod
    def generate_gcode(
        sheet_width: float,
        sheet_height: float,
        layout_geometry: List[Dict[str, Any]],
        output_path: str,
        feed_rate_mm_min: float = 3000.0,
        laser_power_watts: float = 3000.0
    ) -> str:
        lines = []
        lines.append("(--------------------------------------------------)")
        lines.append("( LASERNEST AI - INDUSTRIAL CNC G-CODE POSTPROCESSOR )")
        lines.append(f"( SHEET SIZE: {sheet_width} x {sheet_height} MM )")
        lines.append(f"( FEED RATE: {feed_rate_mm_min} MM/MIN | POWER: {laser_power_watts} W )")
        lines.append("(--------------------------------------------------)")
        lines.append("G90 (Absolute Positioning)")
        lines.append("G21 (Units in Millimeters)")
        lines.append("G00 Z5.0 (Retract Nozzle Safe Height)")
        lines.append("M05 (Laser OFF)")
        lines.append(f"F{feed_rate_mm_min:.0f} (Set Cutting Feed Rate)")
        lines.append("")

        for idx, item in enumerate(layout_geometry):
            x_pos = item.get("x", 0.0)
            y_pos = item.get("y", 0.0)
            rot_deg = item.get("rotation", 0.0)
            rot_rad = math.radians(rot_deg)
            part_name = item.get("part_name", f"PART_{idx+1}")

            outer_pts = item.get("geometry", {}).get("outer", [])
            if not outer_pts or len(outer_pts) < 3:
                continue

            lines.append(f"(--- START CUTTING {part_name} AT ({x_pos:.1f}, {y_pos:.1f}) ROTATION {rot_deg}° ---)")

            # Compute transformed starting point
            px0, py0 = outer_pts[0][0], outer_pts[0][1]
            tx0 = px0 * math.cos(rot_rad) - py0 * math.sin(rot_rad) + x_pos
            ty0 = px0 * math.sin(rot_rad) + py0 * math.cos(rot_rad) + y_pos

            # 1. Rapid Move to Part Lead-in Position
            lines.append(f"G00 X{tx0:.3f} Y{ty0:.3f}")
            lines.append("G00 Z0.0 (Pierce Height)")
            lines.append("M03 (Laser ON)")
            lines.append("G04 P100 (Pierce Delay 100ms)")

            # 2. Linear Cutting Interpolation (G01) along outer perimeter
            for pt in outer_pts[1:]:
                px, py = pt[0], pt[1]
                tx = px * math.cos(rot_rad) - py * math.sin(rot_rad) + x_pos
                ty = px * math.sin(rot_rad) + py * math.cos(rot_rad) + y_pos
                lines.append(f"G01 X{tx:.3f} Y{ty:.3f}")

            # Close loop back to start
            lines.append(f"G01 X{tx0:.3f} Y{ty0:.3f}")
            lines.append("M05 (Laser OFF)")
            lines.append("G00 Z5.0 (Retract Nozzle)")
            lines.append("")

        lines.append("G00 X0.0 Y0.0 (Return Home)")
        lines.append("M30 (Program End)")

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        content = "\n".join(lines)
        with open(output_path, "w") as f:
            f.write(content)

        return output_path
