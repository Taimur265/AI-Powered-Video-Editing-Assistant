from fastapi import APIRouter
from .endpoints import auth, projects, footage, timeline, assets, export

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(footage.router, prefix="/footage", tags=["Footage"])
api_router.include_router(timeline.router, prefix="/timeline", tags=["Timeline"])
api_router.include_router(assets.router, prefix="/assets", tags=["Assets"])
api_router.include_router(export.router, prefix="/export", tags=["Export"])
