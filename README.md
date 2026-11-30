<p align="center"><img src="docs/cover.png" width="100%" alt="LaserNest AI: a camera maps the leftover metal sheet, then fits new parts onto it"></p>

<p align="center"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"> <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV"> <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"> <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=white" alt="React"></p>

# LaserNest AI – Intelligent Material Optimization & Nesting Platform

LaserNest AI is an Industry 4.0 intelligent material optimization and nesting software platform for industrial laser cutting systems. It automates sheet boundary and remnant detection via computer vision, parses irregular 2D part geometry from DXF files, optimizes part placement using a hybrid Genetic Algorithm + Simulated Annealing engine, generates manufacturing-ready DXF output and PDF reports, and delivers real-time analytics.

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

1. **Automatic Sheet & Remnant Detection**: Classical OpenCV computer vision pipeline extracts outer boundaries, internal cutouts, and calibrates pixel distances to real-world millimeters.
2. **CAD / DXF Import**: Parses `LINE`, `LWPOLYLINE`, `POLYLINE`, `ARC`, `CIRCLE`, `SPLINE` entities using `ezdxf` and validates closed 2D loops.
3. **Irregular Part Nesting**: Handles arbitrary polygons, L-shapes, circular geometries, and internal part holes using `Shapely`.
4. **Hybrid Nesting Engine**: Combines Bottom-Left-Fill (BLF) initial heuristics with Genetic Algorithm evolution and Simulated Annealing local refinement.
5. **Manufacturing Output**: Exports layered industrial DXF files (`SHEET`, `PARTS`, `CUT`, `REFERENCE`) and PDF executive summary reports.
6. **Real-time Analytics Dashboard**: Database-driven tracking of average yield, scrap percentage, parts per sheet, material saved, and cost savings in INR.

---

## 🛠️ Quick Start & Running Locally

### 1. Backend Setup

```bash
# Navigate to project root
cd lasernest-ai

# Seed database with machines, materials, and parts
python scripts/seed_database.py

# Start FastAPI server
uvicorn backend.app.main:app --reload --port 8000
```

FastAPI Documentation: `http://127.0.0.1:8000/docs`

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
# Run Pytest suite for geometry, nesting engine, and APIs
pytest backend/tests/
```

---

## 🐳 Docker Deployment

```bash
docker compose up --build
```
