from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from datetime import datetime

# --- Machine Schemas ---
class MachineBase(BaseModel):
    name: str
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    machine_type: str = "Fiber"
    bed_width_mm: float
    bed_height_mm: float
    max_material_thickness: float = 25.0
    supported_materials: List[str] = []
    kerf_default_mm: float = 0.2

class MachineCreate(MachineBase):
    pass

class MachineResponse(MachineBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Material Schemas ---
class MaterialBase(BaseModel):
    name: str
    grade: Optional[str] = None
    thickness_mm: float
    density: float = 7.85
    cost_per_kg: float = 100.0
    cost_per_sheet: float = 5000.0

class MaterialCreate(MaterialBase):
    pass

class MaterialResponse(MaterialBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Sheet Schemas ---
class SheetCreate(BaseModel):
    machine_id: Optional[str] = None
    material_id: Optional[str] = None
    width_mm: float
    height_mm: float
    image_path: Optional[str] = None
    detected_geometry: Optional[Dict[str, Any]] = None
    calibration_data: Optional[Dict[str, Any]] = None
    usable_area_mm2: Optional[float] = None

class SheetResponse(BaseModel):
    id: str
    machine_id: Optional[str] = None
    material_id: Optional[str] = None
    width_mm: float
    height_mm: float
    image_path: Optional[str] = None
    detected_geometry: Optional[Dict[str, Any]] = None
    usable_area_mm2: float
    created_at: datetime

    class Config:
        from_attributes = True

class SheetAnalysisResponse(BaseModel):
    status: str
    sheet_polygon: List[List[float]]
    holes: List[List[List[float]]]
    usable_area_mm2: float
    confidence: float
    pixel_dimensions: List[int]
    estimated_dimensions_mm: List[float]
    calibration_method: str
    visualization_url: Optional[str] = None

# --- Part Schemas ---
class PartCreate(BaseModel):
    name: str
    source_file: Optional[str] = None
    geometry: Dict[str, Any]  # {outer: [[x,y]...], holes: [[[x,y]...]]}
    width_mm: float
    height_mm: float
    area_mm2: float
    allowed_rotation: List[int] = [0, 90, 180, 270]

class PartResponse(BaseModel):
    id: str
    name: str
    source_file: Optional[str] = None
    geometry: Dict[str, Any]
    width_mm: float
    height_mm: float
    area_mm2: float
    allowed_rotation: List[int]
    created_at: datetime

    class Config:
        from_attributes = True

# --- Nest Job Schemas ---
class JobPartInput(BaseModel):
    part_id: str
    quantity: int = 1

class NestJobCreate(BaseModel):
    machine_id: str
    material_id: str
    sheet_id: str
    parts: List[JobPartInput]
    objective: str = "MINIMIZE_WASTE"
    kerf_mm: float = 0.2
    spacing_mm: float = 1.0
    time_limit_seconds: Optional[int] = 30

class NestResultResponse(BaseModel):
    id: str
    job_id: str
    layout_geometry: List[Dict[str, Any]]
    utilization_percent: float
    scrap_percent: float
    parts_requested: int
    parts_placed: int
    estimated_material_cost: float
    estimated_savings: float
    optimization_time: float
    algorithm: str
    created_at: datetime

    class Config:
        from_attributes = True

class NestJobResponse(BaseModel):
    id: str
    machine_id: str
    material_id: str
    sheet_id: str
    objective: str
    kerf_mm: float
    spacing_mm: float
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[NestResultResponse] = None

    class Config:
        from_attributes = True

# --- Analytics Schemas ---
class AnalyticsSummary(BaseModel):
    total_jobs: int
    avg_utilization: float
    avg_scrap: float
    total_parts_produced: int
    total_material_saved_percent: float
    total_cost_saved_inr: float
    remnants_reused: int
