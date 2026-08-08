from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.db_models import Material
from app.schemas.schemas import MaterialCreate, MaterialResponse

router = APIRouter()

@router.get("", response_model=List[MaterialResponse])
def get_materials(db: Session = Depends(get_db)):
    return db.query(Material).all()

@router.post("", response_model=MaterialResponse)
def create_material(material_in: MaterialCreate, db: Session = Depends(get_db)):
    material = Material(**material_in.dict())
    db.add(material)
    db.commit()
    db.refresh(material)
    return material
