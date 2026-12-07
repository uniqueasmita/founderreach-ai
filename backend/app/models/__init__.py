
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Text, Float, DateTime,
    ForeignKey, UniqueConstraint
)
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship

from app.database import Base


def new_id():
    return str(uuid.uuid4())


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(String(36), primary_key=True, default=new_id)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255))
    education = Column(Text)
    skills = Column(JSON, default=list)
    interests = Column(JSON, default=list)
    experience = Column(Text)
    projects = Column(JSON, default=list)
    career_goals = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Startup(Base):
    __tablename__ = "startups"

    id = Column(String(36), primary_key=True, default=new_id)
    name = Column(String(200), unique=True, nullable=False)
    website = Column(String(500))
    industry = Column(String(100))
    location = Column(String(150))
    description = Column(Text)
    stage = Column(String(100))
    employee_range = Column(String(100))
    source_url = Column(Text)
    relevance_reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    founders = relationship(
        "Founder",
        back_populates="startup",
        cascade="all, delete-orphan"
    )


class Founder(Base):
    __tablename__ = "founders"

    id = Column(String(36), primary_key=True, default=new_id)
    startup_id = Column(
        String(36),
        ForeignKey("startups.id"),
        nullable=False
    )
    full_name = Column(String(200), nullable=False)
    designation = Column(String(150))
    linkedin_url = Column(Text)
    bio = Column(Text)
    source_url = Column(Text)

    startup = relationship("Startup", back_populates="founders")
    contacts = relationship(
        "FounderContact",
        back_populates="founder",
        cascade="all, delete-orphan"
    )


class FounderContact(Base):
    __tablename__ = "founder_contacts"

    id = Column(String(36), primary_key=True, default=new_id)
    founder_id = Column(
        String(36),
        ForeignKey("founders.id"),
        nullable=False
    )
    email = Column(String(255))
    source_url = Column(Text)
    verification_status = Column(String(50), default="unknown")
    verification_method = Column(String(100))
    verified_at = Column(DateTime)

    founder = relationship("Founder", back_populates="contacts")


class Match(Base):
    __tablename__ = "matches"

    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(
        String(36),
        ForeignKey("user_profiles.id"),
        nullable=False
    )
    founder_id = Column(
        String(36),
        ForeignKey("founders.id"),
        nullable=False
    )
    score = Column(Float, nullable=False)
    match_reasons = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "founder_id"),
    )


class EmailDraft(Base):
    __tablename__ = "email_drafts"

    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(
        String(36),
        ForeignKey("user_profiles.id"),
        nullable=False
    )
    founder_id = Column(
        String(36),
        ForeignKey("founders.id"),
        nullable=False
    )
    subject = Column(Text)
    body = Column(Text)
    generation_method = Column(String(100))
    status = Column(String(50), default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class OutreachEvent(Base):
    __tablename__ = "outreach_events"

    id = Column(String(36), primary_key=True, default=new_id)
    email_draft_id = Column(
        String(36),
        ForeignKey("email_drafts.id"),
        nullable=False
    )
    event_type = Column(String(100), nullable=False)
    notes = Column(Text)
    event_date = Column(DateTime, default=datetime.utcnow)
