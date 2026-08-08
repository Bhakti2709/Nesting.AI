import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.db_models import Sheet
from app.schemas.schemas import SheetCreate, SheetResponse, SheetAnalysisResponse
from app.cv.ai_model import get_vision_model

router = APIRouter()

@router.post("/analyze", response_model=SheetAnalysisResponse)
async def analyze_sheet(
    file: UploadFile = File(...),
    known_width_mm: float = Form(3000.0),
    known_height_mm: float = Form(1500.0),
    vision_mode: str = Form("HYBRID")
):
    upload_dir = os.path.abspath("./storage/uploads/sheets")
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        model = get_vision_model(vision_mode)
        res = model.analyze_image(file_path, known_width_mm, known_height_mm)
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Sheet AI vision analysis failed: {str(e)}")

@router.post("", response_model=SheetResponse)
def create_sheet(sheet_in: SheetCreate, db: Session = Depends(get_db)):
    sheet = Sheet(**sheet_in.dict())
    if not sheet.usable_area_mm2:
        sheet.usable_area_mm2 = sheet.width_mm * sheet.height_mm
    db.add(sheet)
    db.commit()
    db.refresh(sheet)
    return sheet
