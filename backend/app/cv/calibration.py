import numpy as np

class CalibrationManager:
    """
    Calibrates pixel dimensions to real-world millimeters.
    """
    @staticmethod
    def calibrate_from_dimensions(img_width_px: int, img_height_px: int, real_width_mm: float, real_height_mm: float):
        pixels_per_mm_x = img_width_px / real_width_mm if real_width_mm > 0 else 1.0
        pixels_per_mm_y = img_height_px / real_height_mm if real_height_mm > 0 else 1.0
        
        return {
            "pixels_per_mm_x": float(pixels_per_mm_x),
            "pixels_per_mm_y": float(pixels_per_mm_y),
            "mm_per_pixel_x": float(1.0 / pixels_per_mm_x),
            "mm_per_pixel_y": float(1.0 / pixels_per_mm_y)
        }

    @staticmethod
    def pixels_to_mm(points_px: list, calib_data: dict) -> list:
        mm_x = calib_data.get("mm_per_pixel_x", 1.0)
        mm_y = calib_data.get("mm_per_pixel_y", 1.0)
        return [[float(pt[0] * mm_x), float(pt[1] * mm_y)] for pt in points_px]

    @staticmethod
    def mm_to_pixels(points_mm: list, calib_data: dict) -> list:
        px_x = calib_data.get("pixels_per_mm_x", 1.0)
        px_y = calib_data.get("pixels_per_mm_y", 1.0)
        return [[int(pt[0] * px_x), int(pt[1] * px_y)] for pt in points_mm]
