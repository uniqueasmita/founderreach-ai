
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Startup

router = APIRouter(prefix="/api/startups", tags=["Startups"])


@router.get("/")
def get_startups(
    search: str = None,
    industry: str = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(Startup)

    if search:
        query = query.filter(Startup.name.ilike(f"%{search}%"))

    if industry:
        query = query.filter(Startup.industry.ilike(f"%{industry}%"))

    startups = query.order_by(Startup.name).limit(
        min(max(limit, 1), 200)
    ).all()

    return [
        {
            "id": s.id,
            "name": s.name,
            "website": s.website,
            "industry": s.industry,
            "location": s.location,
            "description": s.description,
            "stage": s.stage,
            "employee_range": s.employee_range,
            "source_url": s.source_url,
        }
        for s in startups
    ]


@router.get("/{startup_id}")
def get_startup(startup_id: str, db: Session = Depends(get_db)):
    startup = db.query(Startup).filter(
        Startup.id == startup_id
    ).first()

    if not startup:
        raise HTTPException(status_code=404, detail="Startup not found")

    return {
        "id": startup.id,
        "name": startup.name,
        "website": startup.website,
        "industry": startup.industry,
        "location": startup.location,
        "description": startup.description,
        "stage": startup.stage,
        "employee_range": startup.employee_range,
        "source_url": startup.source_url,
    }
