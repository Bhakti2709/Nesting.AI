import os
import sys
import subprocess
import time

def run_lasernest():
    print("=" * 60)
    print("🚀 LASERNEST AI – FULL-STACK APPLICATION LAUNCHER")
    print("=" * 60)

    project_root = os.path.abspath(os.path.dirname(__file__))
    os.chdir(project_root)

    # 1. Verify Storage Directories
    print("\n[1/4] Initializing Storage Directories...")
    os.makedirs("./storage/uploads/sheets", exist_ok=True)
    os.makedirs("./storage/uploads/parts", exist_ok=True)
    os.makedirs("./storage/processed/overlays", exist_ok=True)
    os.makedirs("./storage/exports/dxf", exist_ok=True)
    os.makedirs("./storage/exports/reports", exist_ok=True)
    print("      Storage directories ready.")

    # 2. Seed Database
    print("\n[2/4] Seeding Database...")
    try:
        subprocess.run([sys.executable, "scripts/seed_database.py"], check=True)
    except Exception as e:
        print(f"      Warning: Database seed step output: {e}")

    # 3. Run Test Suite
    print("\n[3/4] Running Automated Test Suite...")
    try:
        res = subprocess.run([sys.executable, "-m", "pytest", "backend/tests/"], capture_output=True, text=True)
        if res.returncode == 0:
            print("      All backend tests PASSED cleanly! (100% Health)")
        else:
            print("      Test output summary:")
            print(res.stdout[-300:] if res.stdout else res.stderr[-300:])
    except Exception as e:
        print(f"      Test execution note: {e}")

    # 4. Start FastAPI Server
    print("\n[4/4] Starting LaserNest AI FastAPI Server on http://127.0.0.1:8000 ...")
    print("      OpenAPI Docs: http://127.0.0.1:8000/docs")
    print("      Press Ctrl+C to stop the server.\n")

    try:
        import uvicorn
        sys.path.append(os.path.join(project_root, "backend"))
        uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
    except KeyboardInterrupt:
        print("\n👋 LaserNest AI Server stopped.")

if __name__ == "__main__":
    run_lasernest()
