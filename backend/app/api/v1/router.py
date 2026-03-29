"""Main API v1 router aggregating all sub-routers."""

from fastapi import APIRouter

api_router = APIRouter(prefix="/api/v1")


# Sub-routers will be included here as they are implemented.
# Example:
#   from app.api.v1.auth import router as auth_router
#   api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
