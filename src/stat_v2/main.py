from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from pathlib import Path

from stat_v2.api.leads import router as leads_router
from stat_v2.api.students import router as students_router
from stat_v2.api.drafts import router as drafts_router
from stat_v2.ports.message_writer import ModelUnavailable

app = FastAPI(title="STAT")
app.include_router(leads_router)
app.include_router(students_router)
app.include_router(drafts_router)

@app.exception_handler(ValueError)
async def domain_error(request, exc: ValueError):
    if isinstance(exc, ValidationError):
        raise exc
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(ModelUnavailable)
async def model_down(request, exc: ModelUnavailable):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


static_dir = Path(__file__).resolve().parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="ui")