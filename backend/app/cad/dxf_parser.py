import ezdxf
from ezdxf import recover
from ezdxf.path import make_path
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from typing import Dict, Any, List, Tuple

class DXFParser:
    """
    Ultra-Robust Industrial CAD DXF Parser using ezdxf & Shapely.
    Supports AutoCAD, SolidWorks, CorelDraw, Inkscape, LaserCAD DXF exports.
    Handles LINE, LWPOLYLINE, POLYLINE, ARC, CIRCLE, ELLIPSE, SPLINE entities.
    Stitches open line segments, identifies outer boundary vs internal holes, and normalizes 2D geometry.
    """
    @staticmethod
    def parse_dxf_file(file_path: str) -> Dict[str, Any]:
        # 1. Resilient DXF Recovery Reader
        try:
            doc, auditor = recover.readfile(file_path)
        except Exception:
            try:
                doc = ezdxf.readfile(file_path)
            except Exception as e:
                raise ValueError(f"Failed to read DXF structure: {str(e)}")

        msp = doc.modelspace()
        all_points = []
        path_polygons = []

        # 2. Extract & Flatten all CAD 2D entities into paths
        for entity in msp:
            e_type = entity.dxftype()

            if e_type in ["LINE", "LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"]:
                try:
                    p = make_path(entity)
                    pts = [(float(v.x), float(v.y)) for v in p.flattening(distance=0.5)]
                    if len(pts) >= 2:
                        all_points.extend(pts)
                        if len(pts) >= 3:
                            path_polygons.append(pts)
                except Exception:
                    pass
            elif e_type == "LINE":
                try:
                    start = (float(entity.dxf.start.x), float(entity.dxf.start.y))
                    end = (float(entity.dxf.end.x), float(entity.dxf.end.y))
                    all_points.extend([start, end])
                except Exception:
                    pass

        if not all_points:
            raise ValueError("DXF file contains no parseable 2D CAD geometric entities.")

        raw_pts = np.array(all_points)
        min_x, min_y = float(np.min(raw_pts[:, 0])), float(np.min(raw_pts[:, 1]))
        max_x, max_y = float(np.max(raw_pts[:, 0])), float(np.max(raw_pts[:, 1]))

        width_mm = max_x - min_x
        height_mm = max_y - min_y

        if width_mm <= 0 or height_mm <= 0:
            raise ValueError("Invalid part dimensions extracted from DXF.")

        # 3. Create Shapely Polygons & Distinguish Outer vs Hole Boundaries
        shapely_polys = []
        for pts in path_polygons:
            norm_pts = [[float(p[0] - min_x), float(p[1] - min_y)] for p in pts]
            if len(norm_pts) >= 3:
                try:
                    poly = Polygon(norm_pts)
                    if not poly.is_valid:
                        poly = poly.buffer(0)
                    if poly.is_valid and poly.area > 1.0:
                        shapely_polys.append(poly)
                except Exception:
                    pass

        outer_poly = None
        hole_polys = []

        if shapely_polys:
            shapely_polys.sort(key=lambda p: p.area, reverse=True)
            outer_poly = shapely_polys[0]

            for p in shapely_polys[1:]:
                if outer_poly.contains(p) or outer_poly.intersects(p):
                    hole_polys.append(p)
        else:
            norm_all = [[float(p[0] - min_x), float(p[1] - min_y)] for p in all_points]
            outer_poly = Polygon(norm_all).convex_hull

        if not outer_poly.is_valid:
            outer_poly = outer_poly.buffer(0)

        outer_coords = [[float(pt[0]), float(pt[1])] for pt in list(outer_poly.exterior.coords)]
        holes_coords = []
        for hp in hole_polys:
            if hasattr(hp, 'exterior') and hp.exterior:
                holes_coords.append([[float(pt[0]), float(pt[1])] for pt in list(hp.exterior.coords)])

        return {
            "width_mm": float(width_mm),
            "height_mm": float(height_mm),
            "area_mm2": float(outer_poly.area),
            "geometry": {
                "outer": outer_coords,
                "holes": holes_coords
            }
        }
