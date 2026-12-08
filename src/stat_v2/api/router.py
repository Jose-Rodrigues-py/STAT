from fastapi import APIRouter

from stat_v2.api import leads, students

api_router = APIRouter()

api_router.include_router(leads.router)
api_router.include_router(students.router)