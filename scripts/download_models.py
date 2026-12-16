import os


def check_or_download_models():
    model_dir = os.path.abspath("./models")
    os.makedirs(model_dir, exist_ok=True)
    model_file = os.path.join(model_dir, "sheet_segmentation.onnx")

    print(f"[MODEL MANAGER] Checking model directory: {model_dir}")

    if os.path.exists(model_file) and os.path.getsize(model_file) > 1024:
        print(f"[MODEL MANAGER] Found ONNX weights: {model_file} ({os.path.getsize(model_file)} bytes)")
        print("[MODEL MANAGER] Active Vision Modes: CLASSICAL_CV, ML_SEGMENTATION, HYBRID.")
    else:
        print("[MODEL MANAGER] No trained ONNX weights found at models/sheet_segmentation.onnx.")
        print("[MODEL MANAGER] Running natively with OpenCV classical contour detection (SheetDetectorCV).")
        print("[MODEL MANAGER] To enable neural segmentation, place a trained ONNX model at that path.")


if __name__ == "__main__":
    check_or_download_models()
