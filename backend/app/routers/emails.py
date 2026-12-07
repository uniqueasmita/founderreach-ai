
from datetime import datetime
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    UserProfile,
    Founder,
    Startup,
    EmailDraft,
    OutreachEvent
)

router = APIRouter(prefix="/api/emails", tags=["Email Generation"])


class EmailRequest(BaseModel):
    user_name: str
    skills: List[str]
    projects: List[str] = Field(default_factory=list)
    career_goals: str = ""
    founder_name: str
    startup_name: str
    industry: str
    description: str = ""


class EmailDraftRequest(BaseModel):
    user_id: str
    founder_id: str
    subject: str
    body: str


class OutreachStatusRequest(BaseModel):
    user_id: str
    status: Literal[
        "draft", "ready", "contacted",
        "replied", "follow_up", "closed"
    ]
    notes: Optional[str] = None


@router.post("/generate")
def generate_email(data: EmailRequest):

    skills = ", ".join(data.skills[:4])
    projects = ", ".join(data.projects[:2])

    subject = f"Interested in contributing to {data.startup_name}"

    body = f"""Hi {data.founder_name},

I recently came across {data.startup_name} and was interested
in the work you are doing in the {data.industry} space.

I'm {data.user_name}, with experience in {skills}.
I have also worked on projects including {projects}.

Your work on {data.description} caught my attention.
I'm currently looking for opportunities to contribute
to an early-stage startup.

I'd love to connect and learn more about your work
and any potential opportunities to collaborate.

Looking forward to hearing from you.

Best regards,
{data.user_name}"""

    return {
        "status": "success",
        "subject": subject,
        "email_body": body,
        "startup": data.startup_name,
        "founder": data.founder_name
    }


# SAVE EMAIL DRAFT
@router.post("/drafts")
def save_draft(data: EmailDraftRequest, db: Session = Depends(get_db)):

    profile = db.query(UserProfile).filter(
        UserProfile.id == data.user_id
    ).first()

    founder = db.query(Founder).filter(
        Founder.id == data.founder_id
    ).first()

    if not profile:
        raise HTTPException(404, "User profile not found")

    if not founder:
        raise HTTPException(404, "Founder not found")

    if not data.subject.strip() or not data.body.strip():
        raise HTTPException(400, "Subject and email body are required")

    draft = EmailDraft(
        user_id=data.user_id,
        founder_id=data.founder_id,
        subject=data.subject,
        body=data.body,
        generation_method="Template-based",
        status="draft"
    )

    try:
        db.add(draft)
        db.flush()

        db.add(OutreachEvent(
            email_draft_id=draft.id,
            event_type="draft",
            notes="Email draft created"
        ))

        db.commit()
        db.refresh(draft)

        return {
            "status": "success",
            "message": "Email draft saved successfully",
            "draft_id": draft.id
        }

    except Exception:
        db.rollback()
        raise HTTPException(500, "Unable to save email draft")


# GET SINGLE DRAFT
@router.get("/drafts/{draft_id}")
def get_draft(
    draft_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):

    draft = db.query(EmailDraft).filter(
        EmailDraft.id == draft_id,
        EmailDraft.user_id == user_id
    ).first()

    if not draft:
        raise HTTPException(404, "Email draft not found")

    return {
        "status": "success",
        "draft_id": draft.id,
        "user_id": draft.user_id,
        "founder_id": draft.founder_id,
        "subject": draft.subject,
        "body": draft.body,
        "generation_method": draft.generation_method,
        "draft_status": draft.status
    }


# UPDATE EMAIL DRAFT
@router.put("/drafts/{draft_id}")
def update_draft(
    draft_id: str,
    data: EmailDraftRequest,
    db: Session = Depends(get_db)
):

    draft = db.query(EmailDraft).filter(
        EmailDraft.id == draft_id,
        EmailDraft.user_id == data.user_id
    ).first()

    if not draft:
        raise HTTPException(404, "Email draft not found")

    if draft.founder_id != data.founder_id:
        raise HTTPException(400, "Founder does not match this draft")

    if not data.subject.strip() or not data.body.strip():
        raise HTTPException(400, "Subject and email body are required")

    draft.subject = data.subject
    draft.body = data.body
    draft.updated_at = datetime.utcnow()

    try:
        db.add(OutreachEvent(
            email_draft_id=draft.id,
            event_type="updated",
            notes="Email draft updated"
        ))

        db.commit()

        return {
            "status": "success",
            "message": "Email draft updated successfully",
            "draft_id": draft.id
        }

    except Exception:
        db.rollback()
        raise HTTPException(500, "Unable to update email draft")


# UPDATE OUTREACH STATUS
@router.patch("/drafts/{draft_id}/status")
def update_outreach_status(
    draft_id: str,
    data: OutreachStatusRequest,
    db: Session = Depends(get_db)
):

    draft = db.query(EmailDraft).filter(
        EmailDraft.id == draft_id,
        EmailDraft.user_id == data.user_id
    ).first()

    if not draft:
        raise HTTPException(404, "Email draft not found")

    try:
        draft.status = data.status
        draft.updated_at = datetime.utcnow()

        db.add(OutreachEvent(
            email_draft_id=draft.id,
            event_type=data.status,
            notes=data.notes or f"Status changed to {data.status}"
        ))

        db.commit()

        return {
            "status": "success",
            "message": "Outreach status updated successfully",
            "draft_id": draft.id,
            "outreach_status": draft.status
        }

    except Exception:
        db.rollback()
        raise HTTPException(500, "Unable to update outreach status")


# GET ALL OUTREACH RECORDS FOR A USER
@router.get("/outreach/{user_id}")
def get_outreach_records(
    user_id: str,
    db: Session = Depends(get_db)
):

    drafts = db.query(
        EmailDraft, Founder, Startup
    ).join(
        Founder, EmailDraft.founder_id == Founder.id
    ).join(
        Startup, Founder.startup_id == Startup.id
    ).filter(
        EmailDraft.user_id == user_id
    ).order_by(
        EmailDraft.updated_at.desc()
    ).all()

    records = []

    for draft, founder, startup in drafts:

        events = db.query(OutreachEvent).filter(
            OutreachEvent.email_draft_id == draft.id
        ).order_by(
            OutreachEvent.event_date.desc()
        ).all()

        records.append({
            "draft_id": draft.id,
            "founder_id": founder.id,
            "founder_name": founder.full_name,
            "designation": founder.designation,
            "startup_name": startup.name,
            "industry": startup.industry,
            "subject": draft.subject,
            "status": draft.status,
            "created_at": (
                draft.created_at.isoformat()
                if draft.created_at else None
            ),
            "updated_at": (
                draft.updated_at.isoformat()
                if draft.updated_at else None
            ),
            "events": [
                {
                    "event_type": event.event_type,
                    "notes": event.notes,
                    "event_date": (
                        event.event_date.isoformat()
                        if event.event_date else None
                    )
                }
                for event in events
            ]
        })

    return {
        "total": len(records),
        "records": records
    }
