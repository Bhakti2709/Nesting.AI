import sys
import os
import ezdxf
sys.path.append(os.path.abspath("./backend"))

from app.cad.dxf_parser import DXFParser

def test_dxf_file_parser_with_sample():
    test_dxf_path = os.path.abspath("./storage/uploads/parts/sample_test_part.dxf")
    os.makedirs(os.path.dirname(test_dxf_path), exist_ok=True)

    # Generate a standard test DXF file using ezdxf
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()

    # Outer rectangle 100x80
    msp.add_lwpolyline([(0, 0), (100, 0), (100, 80), (0, 80), (0, 0)])

    # Inner circular hole center (50,40) radius 15
    msp.add_circle((50, 40), radius=15)

    doc.saveas(test_dxf_path)

    # Parse DXF
    res = DXFParser.parse_dxf_file(test_dxf_path)

    assert res["width_mm"] == 100.0
    assert res["height_mm"] == 80.0
    assert res["area_mm2"] > 0
    assert "outer" in res["geometry"]
    assert len(res["geometry"]["outer"]) >= 4
    assert len(res["geometry"]["holes"]) >= 1  # Successfully extracted inner hole
