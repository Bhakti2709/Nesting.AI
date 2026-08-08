import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.db_models import Part
from app.schemas.schemas import PartCreate, PartResponse
from app.cad.dxf_parser import DXFParser

router = APIRouter()

@router.get("", response_model=List[PartResponse])
def get_parts(db: Session = Depends(get_db)):
    return db.query(Part).all()

@router.post("/import", response_model=PartResponse)
async def import_dxf_part(file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = file.filename or "uploaded_part.dxf"
    if not filename.lower().endswith((".dxf", ".dwg")):
        raise HTTPException(status_code=400, detail="Only DXF CAD (.dxf) files are supported.")

    upload_dir = os.path.abspath("./storage/uploads/parts")
    os.makedirs(upload_dir, exist_ok=True)
    safe_filename = filename.replace(" ", "_")
    file_path = os.path.join(upload_dir, safe_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        parsed_geom = DXFParser.parse_dxf_file(file_path)
        part_name = os.path.splitext(safe_filename)[0]

        part = Part(
            name=part_name,
            source_file=file_path,
            geometry=parsed_geom["geometry"],
            width_mm=parsed_geom["width_mm"],
            height_mm=parsed_geom["height_mm"],
            area_mm2=parsed_geom["area_mm2"],
            allowed_rotation=[0, 90, 180, 270]
        )
        db.add(part)
        db.commit()
        db.refresh(part)
        return part
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"DXF Parsing Error: {str(e)}")

@router.post("", response_model=PartResponse)
def create_part(part_in: PartCreate, db: Session = Depends(get_db)):
    part = Part(**part_in.dict())
    db.add(part)
    db.commit()
    db.refresh(part)
    return part
