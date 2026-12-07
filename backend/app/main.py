
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import emails
from app.database import Base, engine
from app import models
from app.routers import startups, founders, profile, matching

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FounderReach API",
    description="AI-powered startup founder discovery and outreach",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://founderreach-ai-nine.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register all API routers
app.include_router(startups.router)
app.include_router(founders.router)
app.include_router(profile.router)
app.include_router(matching.router)
app.include_router(emails.router)

@app.get("/")
def home():
    return {"message": "FounderReach API is running"}


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "connected",
        "tables": list(Base.metadata.tables.keys())
    }
