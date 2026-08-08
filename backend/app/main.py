import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db.session import engine, Base, SessionLocal
from app.models.db_models import Machine, Material, Part

# Import router modules
from app.api.v1.routes import machines, materials, sheets, parts, nesting, analytics, exports

# Initialize DB Tables & Auto-Seed Default Entities
Base.metadata.create_all(bind=engine)

def auto_seed_if_empty():
    db = SessionLocal()
    try:
        if db.query(Machine).count() == 0:
            m_list = [
                Machine(name="Fiber 3015", manufacturer="Bodor", model="P3015", machine_type="Fiber 3kW", bed_width_mm=3000, bed_height_mm=1500, kerf_default_mm=0.2),
                Machine(name="Trumpf TruLaser 3030", manufacturer="Trumpf", model="3030", machine_type="CO2 4kW", bed_width_mm=3000, bed_height_mm=1500, kerf_default_mm=0.25),
                Machine(name="Bystronic ByStar Fiber", manufacturer="Bystronic", model="ByStar", machine_type="Fiber 6kW", bed_width_mm=4000, bed_height_mm=2000, kerf_default_mm=0.2),
                Machine(name="CO2 1390", manufacturer="LaserTech", model="1390", machine_type="CO2 150W", bed_width_mm=1300, bed_height_mm=900, kerf_default_mm=0.15)
            ]
            db.add_all(m_list)

        if db.query(Material).count() == 0:
            mat_list = [
                Material(name="Mild Steel", grade="IS2062", thickness_mm=1.0, density=7.85, cost_per_sheet=4500.0),
                Material(name="Stainless Steel", grade="SS304", thickness_mm=2.0, density=8.00, cost_per_sheet=8500.0),
                Material(name="Aluminum", grade="AL6061", thickness_mm=3.0, density=2.70, cost_per_sheet=6200.0),
                Material(name="Brass", grade="C360", thickness_mm=1.5, density=8.50, cost_per_sheet=9800.0)
            ]
            db.add_all(mat_list)

        if db.query(Part).count() == 0:
            p_list = [
                Part(
                    name="Bracket A",
                    geometry={"outer": [[0, 0], [80, 0], [80, 60], [0, 60], [0, 0]], "holes": []},
                    width_mm=80, height_mm=60, area_mm2=4800, allowed_rotation=[0, 90, 180, 270]
                ),
                Part(
                    name="Cover Plate",
                    geometry={"outer": [[0, 0], [120, 0], [120, 90], [0, 90], [0, 0]], "holes": []},
                    width_mm=120, height_mm=90, area_mm2=10800, allowed_rotation=[0, 90, 180, 270]
                ),
                Part(
                    name="Mounting Flange",
                    geometry={"outer": [[0, 0], [150, 0], [150, 150], [0, 150], [0, 0]], "holes": []},
                    width_mm=150, height_mm=150, area_mm2=22500, allowed_rotation=[0, 90, 180, 270]
                ),
                Part(
                    name="L-Support (Irregular)",
                    geometry={"outer": [[0, 0], [100, 0], [100, 40], [40, 40], [40, 100], [0, 100], [0, 0]], "holes": []},
                    width_mm=100, height_mm=100, area_mm2=6400, allowed_rotation=[0, 90, 180, 270]
                ),
                Part(
                    name="Gusset Plate (Triangle)",
                    geometry={"outer": [[0, 0], [90, 0], [0, 70], [0, 0]], "holes": []},
                    width_mm=90, height_mm=70, area_mm2=3150, allowed_rotation=[0, 90, 180, 270]
                )
            ]
            db.add_all(p_list)

        db.commit()
    except Exception as e:
        print(f"[AUTO-SEED] Seeding notice: {e}")
    finally:
        db.close()

auto_seed_if_empty()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="LaserNest AI - Intelligent Material Optimization & Nesting Platform REST API"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure Storage Folders Exist
storage_dir = os.path.abspath("./storage")
os.makedirs(os.path.join(storage_dir, "uploads/sheets"), exist_ok=True)
os.makedirs(os.path.join(storage_dir, "uploads/parts"), exist_ok=True)
os.makedirs(os.path.join(storage_dir, "processed/overlays"), exist_ok=True)
os.makedirs(os.path.join(storage_dir, "exports/dxf"), exist_ok=True)
os.makedirs(os.path.join(storage_dir, "exports/reports"), exist_ok=True)

# Mount Static Files for visual overlays & exported reports
app.mount("/static", StaticFiles(directory=os.path.join(storage_dir, "processed")), name="static")

# Register Versioned Routes
app.include_router(machines.router, prefix=f"{settings.API_V1_STR}/machines", tags=["Machines"])
app.include_router(materials.router, prefix=f"{settings.API_V1_STR}/materials", tags=["Materials"])
app.include_router(sheets.router, prefix=f"{settings.API_V1_STR}/sheets", tags=["Sheets"])
app.include_router(parts.router, prefix=f"{settings.API_V1_STR}/parts", tags=["Parts"])
app.include_router(nesting.router, prefix=f"{settings.API_V1_STR}/nesting", tags=["Nesting Jobs"])
app.include_router(analytics.router, prefix=f"{settings.API_V1_STR}/analytics", tags=["Analytics"])
app.include_router(exports.router, prefix=f"{settings.API_V1_STR}/exports", tags=["Exports"])

@app.get("/")
def root():
    return {
        "status": "online",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
