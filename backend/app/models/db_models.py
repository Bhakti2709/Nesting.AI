import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    jobs = relationship("NestJob", back_populates="user")


class Machine(Base):
    __tablename__ = "machines"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    manufacturer = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    machine_type = Column(String(50), nullable=False)  # Fiber, CO2, Diode
    bed_width_mm = Column(Float, nullable=False)
    bed_height_mm = Column(Float, nullable=False)
    max_material_thickness = Column(Float, default=25.0)
    supported_materials = Column(JSON, default=list)
    kerf_default_mm = Column(Float, default=0.2)
    created_at = Column(DateTime, default=datetime.utcnow)

    sheets = relationship("Sheet", back_populates="machine")
    jobs = relationship("NestJob", back_populates="machine")


class Material(Base):
    __tablename__ = "materials"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)  # Mild Steel, Aluminum, etc.
    grade = Column(String(50), nullable=True)
    thickness_mm = Column(Float, nullable=False)
    density = Column(Float, default=7.85)  # g/cm3
    cost_per_kg = Column(Float, default=100.0)
    cost_per_sheet = Column(Float, default=5000.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    sheets = relationship("Sheet", back_populates="material")
    jobs = relationship("NestJob", back_populates="material")


class Sheet(Base):
    __tablename__ = "sheets"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    machine_id = Column(String(36), ForeignKey("machines.id"), nullable=True)
    material_id = Column(String(36), ForeignKey("materials.id"), nullable=True)
    width_mm = Column(Float, nullable=False)
    height_mm = Column(Float, nullable=False)
    image_path = Column(String(255), nullable=True)
    detected_geometry = Column(JSON, nullable=True)  # {sheet_polygon, holes, cutouts}
    calibration_data = Column(JSON, nullable=True)   # {pixels_per_mm_x, pixels_per_mm_y}
    usable_area_mm2 = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    machine = relationship("Machine", back_populates="sheets")
    material = relationship("Material", back_populates="sheets")
    remnants = relationship("Remnant", back_populates="sheet")
    jobs = relationship("NestJob", back_populates="sheet")


class Remnant(Base):
    __tablename__ = "remnants"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    sheet_id = Column(String(36), ForeignKey("sheets.id"), nullable=False)
    geometry = Column(JSON, nullable=False)
    area_mm2 = Column(Float, nullable=False)
    status = Column(String(50), default="AVAILABLE")  # AVAILABLE, REUSED, DISCARDED
    created_at = Column(DateTime, default=datetime.utcnow)

    sheet = relationship("Sheet", back_populates="remnants")


class Part(Base):
    __tablename__ = "parts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    source_file = Column(String(255), nullable=True)
    geometry = Column(JSON, nullable=False)  # {outer: [[x,y]...], holes: [[[x,y]...]]}
    width_mm = Column(Float, nullable=False)
    height_mm = Column(Float, nullable=False)
    area_mm2 = Column(Float, nullable=False)
    allowed_rotation = Column(JSON, default=lambda: [0, 90, 180, 270])
    created_at = Column(DateTime, default=datetime.utcnow)

    job_parts = relationship("JobPart", back_populates="part")


class NestJob(Base):
    __tablename__ = "nest_jobs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    machine_id = Column(String(36), ForeignKey("machines.id"), nullable=False)
    material_id = Column(String(36), ForeignKey("materials.id"), nullable=False)
    sheet_id = Column(String(36), ForeignKey("sheets.id"), nullable=False)
    objective = Column(String(50), default="MINIMIZE_WASTE")  # MAXIMIZE_PARTS, MINIMIZE_WASTE, PRIORITY_FIRST
    kerf_mm = Column(Float, default=0.2)
    spacing_mm = Column(Float, default=1.0)
    status = Column(String(50), default="QUEUED")  # QUEUED, PROCESSING, COMPLETED, FAILED
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="jobs")
    machine = relationship("Machine", back_populates="jobs")
    material = relationship("Material", back_populates="jobs")
    sheet = relationship("Sheet", back_populates="jobs")
    job_parts = relationship("JobPart", back_populates="job", cascade="all, delete-orphan")
    result = relationship("NestResult", back_populates="job", uselist=False, cascade="all, delete-orphan")
    exports = relationship("Export", back_populates="job", cascade="all, delete-orphan")
    analytics = relationship("Analytics", back_populates="job", uselist=False, cascade="all, delete-orphan")


class JobPart(Base):
    __tablename__ = "job_parts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    job_id = Column(String(36), ForeignKey("nest_jobs.id"), nullable=False)
    part_id = Column(String(36), ForeignKey("parts.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    placed_quantity = Column(Integer, default=0)

    job = relationship("NestJob", back_populates="job_parts")
    part = relationship("Part", back_populates="job_parts")


class NestResult(Base):
    __tablename__ = "nest_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    job_id = Column(String(36), ForeignKey("nest_jobs.id"), nullable=False)
    layout_geometry = Column(JSON, nullable=False)  # Array of placed items [{part_id, x, y, rotation, geometry}]
    utilization_percent = Column(Float, nullable=False)
    scrap_percent = Column(Float, nullable=False)
    parts_requested = Column(Integer, nullable=False)
    parts_placed = Column(Integer, nullable=False)
    estimated_material_cost = Column(Float, default=0.0)
    estimated_savings = Column(Float, default=0.0)
    optimization_time = Column(Float, default=0.0)  # seconds
    algorithm = Column(String(100), default="GA+SA Hybrid")
    created_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("NestJob", back_populates="result")


class Export(Base):
    __tablename__ = "exports"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    job_id = Column(String(36), ForeignKey("nest_jobs.id"), nullable=False)
    file_type = Column(String(20), nullable=False)  # DXF, PDF
    file_path = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("NestJob", back_populates="exports")


class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    job_id = Column(String(36), ForeignKey("nest_jobs.id"), nullable=False)
    utilization_percent = Column(Float, nullable=False)
    scrap_percent = Column(Float, nullable=False)
    parts_per_sheet = Column(Integer, nullable=False)
    material_saved = Column(Float, default=0.0)
    cost_saved = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("NestJob", back_populates="analytics")
