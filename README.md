<div align="center">

<img src="docs/screenshots/nesting_run.png" width="100%" alt="A real LaserNest AI nesting run: 26 L-brackets, plates and gussets placed on an L-shaped offcut while avoiding two holes">

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"> <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV"> <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"> <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=white" alt="React">

**[How it works](#how-it-works)** · **[Architecture](#-system-architecture)** · **[Run it](#-quick-start--running-locally)** · **[Tests](#-running-automated-tests)** · **[Docker](#-docker-deployment)**

</div>

# LaserNest AI – nesting new parts on leftover sheet

A laser-cutting shop throws away a lot of good metal: the offcut left after a job has holes and an odd shape, so nobody wants to measure it again by hand. LaserNest AI maps what is left of the sheet, holes included, and fits the next job's parts onto it.

<sub>Image above: output of `NestingOptimizerEngine.run_optimization` on an L-shaped 1000 × 700 mm offcut with two keep-out holes, 26 parts (8 L-brackets, 8 plates, 10 gussets), 0.2 mm kerf and 1 mm spacing. Every part fits; the empty space on the left is room for the next job.</sub>

## How it works

1. **See the sheet.** A calibrated camera image is turned into a polygon in millimetres, with holes and damaged areas as keep-out zones (OpenCV).
2. **Read the parts.** DXF files are parsed into outlines, including irregular shapes (ezdxf, Shapely).
3. **Place them.** A bottom-left-fill heuristic gives a valid first layout; a genetic algorithm and simulated annealing then try rotations and orders to fit more on the same sheet.
4. **Hand it to the machine.** The layout is exported as a DXF for the laser cutter, with a PDF report of utilization, scrap and cost.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[React Mobile / Web UI] -->|REST API| B[FastAPI Backend Server]
    B --> C[PostgreSQL Database]
    B --> D[OpenCV Vision Pipeline]
    B --> E[Shapely Geometry Engine]
    B --> F[Hybrid GA + SA Nesting Engine]
    B --> G[ezdxf CAD Exporter]
    B --> H[ReportLab PDF Generator]
    
    D -->|Sheet Polygon & Holes| F
    E -->|Collision & Spacing Validation| F
    F -->|Optimized 2D Blueprint| G
    F -->|Analytics Data| H
```

---

## ⚡ Key Features

1. **Automatic Sheet & Remnant Detection**: Classical OpenCV computer vision pipeline (`SheetDetectorCV` using Otsu thresholding, Canny edges, and contour extraction) detects outer sheet boundaries, internal cutouts, and calibrates pixels to millimetres; includes an optional ONNX inference interface (`AISegmentationDetector`) when trained weights are supplied at `models/sheet_segmentation.onnx`.
2. **CAD / DXF Import**: Parses `LINE`, `LWPOLYLINE`, `POLYLINE`, `ARC`, `CIRCLE`, `SPLINE` entities using `ezdxf` and validates closed 2D loops.
3. **Irregular Part Nesting**: Handles arbitrary polygons, L-shapes, circular geometries, and internal part holes using `Shapely`.
4. **Hybrid Nesting Engine**: Combines Bottom-Left-Fill (BLF) initial heuristics with Genetic Algorithm evolution and Simulated Annealing local refinement.
5. **Manufacturing Output**: Exports layered industrial DXF files (`SHEET`, `PARTS`, `CUT`, `REFERENCE`) and PDF executive summary reports.
6. **Real-time Analytics Dashboard**: Database-driven tracking of average yield, scrap percentage, parts per sheet, material saved, and cost savings in INR.

---

## 🛠️ Quick Start & Running Locally

### 1. Backend Setup

```bash
# Clone and enter the repository
git clone https://github.com/Bhakti2709/Nesting.AI.git
cd Nesting.AI

# Install backend dependencies
pip install -r backend/requirements.txt

# Recommended: launch database seed, tests, and FastAPI server from repo root
python run_app.py

# Or seed and start Uvicorn directly (SQLite default; set DATABASE_URL for PostgreSQL)
python scripts/seed_database.py
PYTHONPATH=backend uvicorn app.main:app --reload --port 8000
```

FastAPI Documentation: `http://127.0.0.1:8000/docs`

> **Note:** Default config uses local SQLite (`./lasernest.db`) for zero-setup runs; configure `DATABASE_URL` and `SECRET_KEY` via environment variables / `.env` before deploying outside local development.

### 2. Mobile / Web App Setup

```bash
cd mobile
npm install
npm start
```

React UI: `http://localhost:3000`

---

## 🧪 Running Automated Tests

```bash
# Run Pytest suite for vision, DXF import/export, G-code, geometry, nesting, and APIs
pytest backend/tests/
```

---

## 🐳 Docker Deployment

```bash
docker compose up --build
```
