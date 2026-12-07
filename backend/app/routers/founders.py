
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Founder, Startup

router = APIRouter(prefix="/api/founders", tags=["Founders"])


@router.get("/")
def get_founders(
    search: str = None,
    startup_id: str = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(Founder, Startup).join(
        Startup, Founder.startup_id == Startup.id
    )

    if search:
        query = query.filter(
            Founder.full_name.ilike(f"%{search}%")
        )

    if startup_id:
        query = query.filter(Founder.startup_id == startup_id)

    results = query.limit(min(max(limit, 1), 200)).all()

    return [
        {
            "id": founder.id,
            "full_name": founder.full_name,
            "designation": founder.designation,
            "linkedin_url": founder.linkedin_url,
            "bio": founder.bio,
            "source_url": founder.source_url,
            "startup_id": startup.id,
            "startup_name": startup.name,
            "industry": startup.industry,
            "location": startup.location,
        }
        for founder, startup in results
    ]


@router.get("/{founder_id}")
def get_founder(founder_id: str, db: Session = Depends(get_db)):
    result = db.query(Founder, Startup).join(
        Startup, Founder.startup_id == Startup.id
    ).filter(Founder.id == founder_id).first()

    if not result:
        raise HTTPException(status_code=404, detail="Founder not found")

    founder, startup = result

    return {
        "id": founder.id,
        "full_name": founder.full_name,
        "designation": founder.designation,
        "linkedin_url": founder.linkedin_url,
        "bio": founder.bio,
        "source_url": founder.source_url,
        "startup": {
            "id": startup.id,
            "name": startup.name,
            "website": startup.website,
            "industry": startup.industry,
            "location": startup.location,
            "description": startup.description,
        }
    }
