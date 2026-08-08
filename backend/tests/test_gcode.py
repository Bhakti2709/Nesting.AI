import sys
import os
sys.path.append(os.path.abspath("./backend"))

from app.cad.gcode_generator import GCodeGenerator

def test_gcode_generation():
    output_path = os.path.abspath("./storage/exports/gcode/test_cnc.nc")
    sheet_w = 3000.0
    sheet_h = 1500.0
    layout = [
        {
            "part_id": "p1",
            "part_name": "Bracket A",
            "x": 50.0,
            "y": 50.0,
            "rotation": 0.0,
            "geometry": {"outer": [[0, 0], [80, 0], [80, 60], [0, 60], [0, 0]]}
        }
    ]

    res_path = GCodeGenerator.generate_gcode(sheet_w, sheet_h, layout, output_path)
    assert os.path.exists(res_path) is True
    
    with open(res_path, "r") as f:
        content = f.read()
    
    assert "M03" in content  # Laser ON
    assert "M05" in content  # Laser OFF
    assert "G01" in content  # Linear Cut
    assert "G00" in content  # Rapid Move
