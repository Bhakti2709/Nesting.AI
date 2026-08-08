import sys
import os
sys.path.append(os.path.abspath("./backend"))

from app.cad.dxf_exporter import DXFExporter

def test_dxf_export_creation():
    output_path = os.path.abspath("./storage/exports/dxf/test_output.dxf")
    sheet_w = 3000.0
    sheet_h = 1500.0
    layout = [
        {
            "part_id": "p1",
            "part_name": "Bracket A",
            "x": 100.0,
            "y": 100.0,
            "rotation": 90.0,
            "geometry": {"outer": [[0, 0], [80, 0], [80, 60], [0, 60], [0, 0]]}
        }
    ]

    res_path = DXFExporter.export_nest_layout(sheet_w, sheet_h, layout, output_path)
    assert os.path.exists(res_path) is True
    assert os.path.getsize(res_path) > 0
