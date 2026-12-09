import asyncpg
from fastapi import FastAPI
from fastapi.responses import JSONResponse
import os

from api.routers.student import router as student_router
from api.routers.school import router as school_router
from api.routers.guardian import router as guardian_router
from api.routers.pickup_event import router as pickup_event_router
from api.routers.student_guardian import router as student_guardian_router

from api.exceptions import SchoolNotFoundException

from .config import DATABASE_URL_SYNC

app = FastAPI()

@app.exception_handler(SchoolNotFoundException)
async def school_not_found_exception_handler(_, exc: SchoolNotFoundException):
    return JSONResponse(
        status_code=422,
        content={"detail": f"School with ID {exc.school_id} not found.", "error_code": "SCHOOL_NOT_FOUND"},
    )

async def connect_to_db():
    return await asyncpg.connect(dsn=DATABASE_URL_SYNC)

def main() -> None:
    print("Hello from api!")

@app.get("/health")
async def health_check() -> dict:
    try:
        conn = await connect_to_db()
        await conn.fetchval("SELECT 1")
        return {"db": "ok"}
    except Exception as e:
        return {"db": "error", "message": str(e)}
    finally:
        if 'conn' in locals() and not conn.is_closed():
            await conn.close()
      
app.include_router(student_router)
app.include_router(school_router)
app.include_router(guardian_router)
app.include_router(pickup_event_router)
app.include_router(student_guardian_router)