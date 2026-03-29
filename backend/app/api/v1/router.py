"""Main API v1 router aggregating all sub-routers."""

from fastapi import APIRouter

from app.api.v1.ab_tests import router as ab_tests_router
from app.api.v1.analysis import router as analysis_router
from app.api.v1.auth import router as auth_router
from app.api.v1.projects import router as projects_router
from app.api.v1.upload import router as upload_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(projects_router, prefix="/projects", tags=["projects"])
api_router.include_router(upload_router, prefix="/upload", tags=["upload"])
api_router.include_router(analysis_router, prefix="/analysis", tags=["analysis"])
api_router.include_router(ab_tests_router, prefix="/ab-tests", tags=["ab-tests"])
