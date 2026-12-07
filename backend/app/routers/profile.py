
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import UserProfile

router = APIRouter(prefix="/api/profile", tags=["Profile"])


class ProfileInput(BaseModel):
    full_name: str
    email: str = ""
    education: str = ""
    skills: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    experience: str = ""
    projects: list[str] = Field(default_factory=list)
    career_goals: str = ""


@router.post("/")
def create_profile(data: ProfileInput, db: Session = Depends(get_db)):
    profile = UserProfile(**data.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)

    return {
        "message": "Profile created successfully",
        "user_id": profile.id,
        "full_name": profile.full_name
    }


@router.get("/{user_id}")
def get_profile(user_id: str, db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter(
        UserProfile.id == user_id
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    return {
        "id": profile.id,
        "full_name": profile.full_name,
        "email": profile.email,
        "education": profile.education,
        "skills": profile.skills,
        "interests": profile.interests,
        "experience": profile.experience,
        "projects": profile.projects,
        "career_goals": profile.career_goals
    }
