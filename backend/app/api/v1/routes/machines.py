from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.db_models import Machine
from app.schemas.schemas import MachineCreate, MachineResponse

router = APIRouter()

@router.get("", response_model=List[MachineResponse])
def get_machines(db: Session = Depends(get_db)):
    machines = db.query(Machine).all()
    return machines

@router.post("", response_model=MachineResponse)
def create_machine(machine_in: MachineCreate, db: Session = Depends(get_db)):
    machine = Machine(**machine_in.dict())
    db.add(machine)
    db.commit()
    db.refresh(machine)
    return machine
