import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.db_models import Export, NestJob
from app.cad.gcode_generator import GCodeGenerator

router = APIRouter()

@router.get("/{job_id}/dxf")
def download_dxf(job_id: str, db: Session = Depends(get_db)):
    exp = db.query(Export).filter(Export.job_id == job_id, Export.file_type == "DXF").first()
    if not exp or not os.path.exists(exp.file_path):
        fallback = os.path.abspath(f"./storage/exports/dxf/job_{job_id}.dxf")
        if os.path.exists(fallback):
            return FileResponse(fallback, media_type="application/dxf", filename=f"lasernest_job_{job_id[:8]}.dxf")
        raise HTTPException(status_code=404, detail="DXF file not found for this job.")
    return FileResponse(exp.file_path, media_type="application/dxf", filename=f"lasernest_job_{job_id[:8]}.dxf")

@router.get("/{job_id}/pdf")
def download_pdf(job_id: str, db: Session = Depends(get_db)):
    exp = db.query(Export).filter(Export.job_id == job_id, Export.file_type == "PDF").first()
    if not exp or not os.path.exists(exp.file_path):
        fallback = os.path.abspath(f"./storage/exports/reports/job_{job_id}.pdf")
        if os.path.exists(fallback):
            return FileResponse(fallback, media_type="application/pdf", filename=f"lasernest_report_{job_id[:8]}.pdf")
        raise HTTPException(status_code=404, detail="PDF report not found for this job.")
    return FileResponse(exp.file_path, media_type="application/pdf", filename=f"lasernest_report_{job_id[:8]}.pdf")

@router.get("/{job_id}/gcode")
def download_gcode(job_id: str, db: Session = Depends(get_db)):
    job = db.query(NestJob).filter(NestJob.id == job_id).first()
    if not job or not job.result:
        raise HTTPException(status_code=404, detail="Job or result not found.")

    gcode_path = os.path.abspath(f"./storage/exports/gcode/job_{job_id}.nc")
    sheet_w = job.sheet.width_mm if job.sheet else 3000.0
    sheet_h = job.sheet.height_mm if job.sheet else 1500.0

    GCodeGenerator.generate_gcode(
        sheet_w,
        sheet_h,
        job.result.layout_geometry,
        gcode_path
    )

    return FileResponse(gcode_path, media_type="text/plain", filename=f"lasernest_cnc_{job_id[:8]}.nc")
