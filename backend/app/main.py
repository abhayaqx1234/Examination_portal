from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.utils.seed_admin import seed_admin_user
import app.models  # Ensure all models are registered

# Import routers
from app.routers import (
    health,
    auth,
    students,
    categories,
    subjects,
    questions,
    examinations,
    attempts,
    results
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database schema exists (for development SQLite / initial setup)
    Base.metadata.create_all(bind=engine)
    # Seed default administrator if not present
    seed_admin_user()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Production-grade Backend API for the Online Examination Portal with Question Bank Management",
    lifespan=lifespan
)

# CORS Middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base health router
app.include_router(health.router)

# API v1 Routers
api_prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=api_prefix)
app.include_router(students.router, prefix=api_prefix)
app.include_router(categories.router, prefix=api_prefix)
app.include_router(subjects.router, prefix=api_prefix)
app.include_router(questions.router, prefix=api_prefix)
app.include_router(examinations.router, prefix=api_prefix)
app.include_router(attempts.router, prefix=api_prefix)
app.include_router(results.router, prefix=api_prefix)


@app.get("/", summary="Root API health and discovery endpoint")
def read_root():
    return {
        "message": "Welcome to the Online Examination Portal API",
        "version": settings.VERSION,
        "docs_url": "/docs",
        "health_check": "/health",
        "api_v1_prefix": settings.API_V1_PREFIX
    }
