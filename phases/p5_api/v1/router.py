from fastapi import APIRouter

from phases.p5_api.v1 import health, meta, recommendations

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(meta.router)
api_router.include_router(recommendations.router)
