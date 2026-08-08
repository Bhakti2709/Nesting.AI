import sys
import os
sys.path.append(os.path.abspath("./backend"))

from app.db.session import SessionLocal, engine, Base
from app.models.db_models import Machine, Material, Part

def seed_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 1. Seed Machines
    if db.query(Machine).count() == 0:
        machines = [
            Machine(name="Fiber 3015", manufacturer="Bodor", model="P3015", machine_type="Fiber 3kW", bed_width_mm=3000, bed_height_mm=1500, kerf_default_mm=0.2),
            Machine(name="Trumpf TruLaser 3030", manufacturer="Trumpf", model="3030", machine_type="CO2 4kW", bed_width_mm=3000, bed_height_mm=1500, kerf_default_mm=0.25),
            Machine(name="Bystronic ByStar Fiber", manufacturer="Bystronic", model="ByStar", machine_type="Fiber 6kW", bed_width_mm=4000, bed_height_mm=2000, kerf_default_mm=0.2),
            Machine(name="CO2 1390", manufacturer="LaserTech", model="1390", machine_type="CO2 150W", bed_width_mm=1300, bed_height_mm=900, kerf_default_mm=0.15)
        ]
        db.add_all(machines)
        print("[SEED] Seeded 4 machines.")

    # 2. Seed Materials
    if db.query(Material).count() == 0:
        materials = [
            Material(name="Mild Steel", grade="IS2062", thickness_mm=1.0, density=7.85, cost_per_sheet=4500.0),
            Material(name="Stainless Steel", grade="SS304", thickness_mm=2.0, density=8.00, cost_per_sheet=8500.0),
            Material(name="Aluminum", grade="AL6061", thickness_mm=3.0, density=2.70, cost_per_sheet=6200.0),
            Material(name="Brass", grade="C360", thickness_mm=1.5, density=8.50, cost_per_sheet=9800.0)
        ]
        db.add_all(materials)
        print("[SEED] Seeded 4 materials.")

    # 3. Seed Parts (Rectangular and Irregular Polygons)
    if db.query(Part).count() == 0:
        parts = [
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
        db.add_all(parts)
        print("[SEED] Seeded 5 standard parts.")

    db.commit()
    db.close()
    print("[SEED] Database seeding complete successfully.")

if __name__ == "__main__":
    seed_db()
