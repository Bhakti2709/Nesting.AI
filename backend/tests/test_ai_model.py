import sys
import os
import cv2
import numpy as np
sys.path.append(os.path.abspath("./backend"))

from app.cv.ai_model import get_vision_model, OpenCVSheetDetector, AISegmentationDetector, HybridSheetDetector

def test_ai_vision_models():
    test_img_path = os.path.abspath("./storage/uploads/sheets/test_sample_sheet.jpg")
    os.makedirs(os.path.dirname(test_img_path), exist_ok=True)

    # Create dummy test image
    dummy = np.zeros((400, 600, 3), dtype=np.uint8)
    cv2.rectangle(dummy, (50, 50), (550, 350), (255, 255, 255), -1)
    cv2.imwrite(test_img_path, dummy)

    # 1. Test Classical CV Model
    cv_model = get_vision_model("CLASSICAL_CV")
    res1 = cv_model.analyze_image(test_img_path, 3000.0, 1500.0)
    assert res1["status"] in ["success", "needs_manual_confirmation"]
    assert res1["usable_area_mm2"] > 0

    # 2. Test ML Segmentation Model
    ai_model = get_vision_model("ML_SEGMENTATION")
    res2 = ai_model.analyze_image(test_img_path, 3000.0, 1500.0)
    assert res2["confidence"] >= 0.80

    # 3. Test Hybrid Model
    hybrid_model = get_vision_model("HYBRID")
    res3 = hybrid_model.analyze_image(test_img_path, 3000.0, 1500.0)
    assert res3["confidence"] >= 0.85
