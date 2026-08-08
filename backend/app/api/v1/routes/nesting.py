import os
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Body
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from shapely.geometry import Polygon
from app.db.session import get_db
from app.models.db_models import Machine, Material, Sheet, Part, NestJob, JobPart, NestResult, Export, Analytics
from app.schemas.schemas import NestJobCreate, NestJobResponse
from app.nesting.optimizer import NestingOptimizerEngine
from app.geometry.validators import LayoutValidator
from app.cv.remnant_detector import RemnantDetector
from app.cad.dxf_exporter import DXFExporter
from app.reports.pdf_generator import PDFReportGenerator

router = APIRouter()
optimizer_engine = NestingOptimizerEngine()

@router.get("/jobs", response_model=List[NestJobResponse])
def get_jobs(db: Session = Depends(get_db)):
    return db.query(NestJob).order_by(NestJob.created_at.desc()).all()

@router.get("/jobs/{job_id}", response_model=NestJobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(NestJob).filter(NestJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return job

@router.post("/jobs", response_model=NestJobResponse)
def create_nest_job(job_in: NestJobCreate, db: Session = Depends(get_db)):
    machine = db.query(Machine).filter(Machine.id == job_in.machine_id).first()
    material = db.query(Material).filter(Material.id == job_in.material_id).first()
    sheet = db.query(Sheet).filter(Sheet.id == job_in.sheet_id).first()

    if not machine or not material or not sheet:
        raise HTTPException(status_code=404, detail="Invalid machine, material, or sheet ID.")

    job = NestJob(
        machine_id=job_in.machine_id,
        material_id=job_in.material_id,
        sheet_id=job_in.sheet_id,
        objective=job_in.objective,
        kerf_mm=job_in.kerf_mm,
        spacing_mm=job_in.spacing_mm,
        status="PROCESSING"
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    parts_payload = []
    for item in job_in.parts:
        part_db = db.query(Part).filter(Part.id == item.part_id).first()
        if part_db:
            jp = JobPart(job_id=job.id, part_id=part_db.id, quantity=item.quantity)
            db.add(jp)
            parts_payload.append({
                "id": part_db.id,
                "name": part_db.name,
                "quantity": item.quantity,
                "geometry": part_db.geometry,
                "width_mm": part_db.width_mm,
                "height_mm": part_db.height_mm,
                "area_mm2": part_db.area_mm2,
                "allowed_rotation": part_db.allowed_rotation
            })

    db.commit()

    det_geom = sheet.detected_geometry or {}
    sheet_poly = det_geom.get("sheet_polygon", [[0, 0], [sheet.width_mm, 0], [sheet.width_mm, sheet.height_mm], [0, sheet.height_mm]])
    sheet_holes = det_geom.get("holes", [])

    res = optimizer_engine.run_optimization(
        sheet_width=sheet.width_mm,
        sheet_height=sheet.height_mm,
        sheet_polygon=sheet_poly,
        sheet_holes=sheet_holes,
        parts_list=parts_payload,
        objective=job_in.objective,
        kerf_mm=job_in.kerf_mm,
        spacing_mm=job_in.spacing_mm,
        time_limit_sec=job_in.time_limit_seconds or 15,
        material_cost_per_sheet=material.cost_per_sheet
    )

    nest_res = NestResult(
        job_id=job.id,
        layout_geometry=res["layout_geometry"],
        utilization_percent=res["utilization_percent"],
        scrap_percent=res["scrap_percent"],
        parts_requested=res["parts_requested"],
        parts_placed=res["parts_placed"],
        estimated_material_cost=res["estimated_material_cost"],
        estimated_savings=res["estimated_savings"],
        optimization_time=res["optimization_time"],
        algorithm=res["algorithm"]
    )
    db.add(nest_res)

    analytics = Analytics(
        job_id=job.id,
        utilization_percent=res["utilization_percent"],
        scrap_percent=res["scrap_percent"],
        parts_per_sheet=res["parts_placed"],
        material_saved=res["utilization_percent"],
        cost_saved=res["estimated_savings"]
    )
    db.add(analytics)

    job.status = "COMPLETED"
    job.completed_at = datetime.utcnow()
    db.commit()

    dxf_path = os.path.abspath(f"./storage/exports/dxf/job_{job.id}.dxf")
    DXFExporter.export_nest_layout(sheet.width_mm, sheet.height_mm, res["layout_geometry"], dxf_path)
    exp_dxf = Export(job_id=job.id, file_type="DXF", file_path=dxf_path)
    db.add(exp_dxf)

    pdf_path = os.path.abspath(f"./storage/exports/reports/job_{job.id}.pdf")
    PDFReportGenerator.generate_pdf_report(
        {"id": job.id, "created_at": str(job.created_at)},
        res,
        pdf_path
    )
    exp_pdf = Export(job_id=job.id, file_type="PDF", file_path=pdf_path)
    db.add(exp_pdf)

    db.commit()
    db.refresh(job)

    return job

@router.post("/validate-layout")
def validate_manual_layout(
    payload: Dict[str, Any] = Body(...)
):
    """
    Validates manual part drag/rotation adjustments in real time.
    Payload: { sheet_width, sheet_height, target_part, target_x, target_y, target_rotation, placed_layout, kerf_mm, spacing_mm }
    """
    sheet_w = payload.get("sheet_width", 3000.0)
    sheet_h = payload.get("sheet_height", 1500.0)
    target = payload.get("target_part", {})
    new_x = float(payload.get("target_x", 0.0))
    new_y = float(payload.get("target_y", 0.0))
    new_rot = float(payload.get("target_rotation", 0.0))
    placed_layout = payload.get("placed_layout", [])
    target_idx = payload.get("target_index", -1)
    kerf_mm = float(payload.get("kerf_mm", 0.2))
    spacing_mm = float(payload.get("spacing_mm", 1.0))

    usable_sheet_poly = Polygon([[0, 0], [sheet_w, 0], [sheet_w, sheet_h], [0, sheet_h]])

    try:
        cand_buf, cand_raw = LayoutValidator.get_transformed_polygon(
            target["geometry"], new_x, new_y, new_rot, kerf_mm, spacing_mm
        )
    except Exception as e:
        return {"valid": False, "message": f"Invalid part geometry: {str(e)}"}

    # Check sheet containment
    if not usable_sheet_poly.contains(cand_buf) and not cand_buf.within(usable_sheet_poly):
        return {"valid": False, "message": "Part extends outside usable sheet metal boundaries."}

    # Check collision with other placed components
    placed_polys = []
    for idx, p in enumerate(placed_layout):
        if idx != target_idx:
            try:
                buf, _ = LayoutValidator.get_transformed_polygon(
                    p["geometry"], p["x"], p["y"], p["rotation"], kerf_mm, spacing_mm
                )
                placed_polys.append(buf)
            except Exception:
                pass

    for other in placed_polys:
        if cand_buf.intersects(other):
            return {"valid": False, "message": "Part overlaps with another nested component."}

    return {"valid": True, "message": "Layout modification valid."}
