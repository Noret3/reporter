from api.v1.constants import API_PREFIX
from api.v1.entrypoints.batches import router as batches_router
from api.v1.entrypoints.reports import router as reports_router
from fastapi import APIRouter

api_router = APIRouter(prefix=f"/{API_PREFIX}")
api_router.include_router(batches_router)
api_router.include_router(reports_router)
