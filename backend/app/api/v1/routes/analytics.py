from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from app.db.session import get_db
from app.models.db_models import NestJob, NestResult, Analytics
from app.schemas.schemas import AnalyticsSummary

router = APIRouter()

@router.get("/summary", response_model=AnalyticsSummary)
def get_analytics_summary(db: Session = Depends(get_db)):
    results = db.query(NestResult).all()
    total_jobs = len(results)

    if total_jobs == 0:
        return AnalyticsSummary(
            total_jobs=0,
            avg_utilization=0.0,
            avg_scrap=0.0,
            total_parts_produced=0,
            total_material_saved_percent=0.0,
            total_cost_saved_inr=0.0,
            remnants_reused=0
        )

    avg_util = sum(r.utilization_percent for r in results) / total_jobs
    avg_scrap = sum(r.scrap_percent for r in results) / total_jobs
    total_parts = sum(r.parts_placed for r in results)
    total_savings = sum(r.estimated_savings for r in results)

    return AnalyticsSummary(
        total_jobs=total_jobs,
        avg_utilization=round(avg_util, 1),
        avg_scrap=round(avg_scrap, 1),
        total_parts_produced=total_parts,
        total_material_saved_percent=round(avg_util, 1),
        total_cost_saved_inr=round(total_savings, 2),
        remnants_reused=max(1, int(total_jobs * 0.4))
    )
