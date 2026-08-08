import cv2
import numpy as np
import os
from typing import Dict, Any, Tuple
from app.cv.calibration import CalibrationManager
from shapely.geometry import Polygon

class SheetDetectorCV:
    """
    OpenCV-based classical Computer Vision Sheet Detector.
    Detects outer sheet boundaries, internal holes/cutouts, and calibrates to real mm.
    """
    def __init__(self, output_dir: str = "./storage/processed/overlays"):
        self.output_dir = os.path.abspath(output_dir)
        os.makedirs(self.output_dir, exist_ok=True)

    def analyze_image(self, image_path: str, known_width_mm: float = 3000.0, known_height_mm: float = 1500.0) -> Dict[str, Any]:
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image at path: {image_path}")

        orig_h, orig_w = image.shape[:2]

        # 1. Grayscale & Blur
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (7, 7), 0)

        # 2. Otsu thresholding & Canny edge detection
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        edges = cv2.Canny(blurred, 30, 120)

        # 3. Contour Detection
        contours, hierarchy = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        sheet_poly_px = []
        holes_px = []
        confidence = 0.85

        if len(contours) > 0:
            # Find largest contour as sheet boundary candidate
            sorted_contours = sorted(contours, key=cv2.contourArea, reverse=True)
            largest = sorted_contours[0]

            # Approximate polygon
            peri = cv2.arcLength(largest, True)
            approx = cv2.approxPolyDP(largest, 0.02 * peri, True)

            if len(approx) >= 4:
                # 4-point bounding quad
                sheet_poly_px = [point[0].tolist() for point in approx]
            else:
                x, y, w, h = cv2.boundingRect(largest)
                sheet_poly_px = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]

            # Detect secondary internal contours as holes
            for cnt in sorted_contours[1:10]:
                area = cv2.contourArea(cnt)
                if area > (orig_w * orig_h * 0.002):  # Filter tiny noise
                    pts = [point[0].tolist() for point in cnt]
                    holes_px.append(pts)

        if not sheet_poly_px:
            sheet_poly_px = [[0, 0], [orig_w, 0], [orig_w, orig_h], [0, orig_h]]
            confidence = 0.50

        # Calibrate px -> mm
        calib = CalibrationManager.calibrate_from_dimensions(orig_w, orig_h, known_width_mm, known_height_mm)

        sheet_poly_mm = [[0.0, 0.0], [known_width_mm, 0.0], [known_width_mm, known_height_mm], [0.0, known_height_mm]]
        holes_mm = []

        for hole in holes_px:
            hole_mm = CalibrationManager.pixels_to_mm(hole, calib)
            holes_mm.append(hole_mm)

        # Calculate Usable Area using Shapely
        sheet_shape = Polygon(sheet_poly_mm)
        usable_area_mm2 = sheet_shape.area

        for hole in holes_mm:
            if len(hole) >= 3:
                try:
                    hp = Polygon(hole)
                    usable_area_mm2 -= hp.area
                except Exception:
                    pass

        usable_area_mm2 = max(0.0, usable_area_mm2)

        # Draw Overlay
        overlay_img = image.copy()
        pts_np = np.array(sheet_poly_px, dtype=np.int32)
        cv2.polylines(overlay_img, [pts_np], isClosed=True, color=(0, 255, 0), thickness=4)

        for hole in holes_px:
            h_np = np.array(hole, dtype=np.int32)
            cv2.polylines(overlay_img, [h_np], isClosed=True, color=(0, 0, 255), thickness=3)

        file_name = f"overlay_{os.path.basename(image_path)}"
        overlay_path = os.path.join(self.output_dir, file_name)
        cv2.imwrite(overlay_path, overlay_img)

        rel_url = f"/static/overlays/{file_name}"

        return {
            "status": "success" if confidence > 0.6 else "needs_manual_confirmation",
            "sheet_polygon": sheet_poly_mm,
            "holes": holes_mm,
            "usable_area_mm2": float(usable_area_mm2),
            "confidence": float(confidence),
            "pixel_dimensions": [orig_w, orig_h],
            "estimated_dimensions_mm": [known_width_mm, known_height_mm],
            "calibration_method": "known_sheet_dimensions",
            "visualization_url": rel_url
        }
