import logging
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app import models
from app.auth.router import router as auth_router
from app.comments.router import router as comments_router
from app.config import settings, validate_settings
from app.database import get_db
from app.tickets.router import router as tickets_router
from app.users.router import router as users_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("supportdesk")


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_settings()
    yield


app = FastAPI(title="SupportDesk API", version="1.0.0", lifespan=lifespan)
origins = []
for origin in settings.cors_origins.split(","):
    if origin.strip():
        origins.append(origin.strip())
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(comments_router)


@app.middleware("http")
async def log_request(request: Request, call_next):
    started = time.monotonic()
    response = await call_next(request)
    route = request.scope.get("route")
    path = "unmatched"
    if route is not None:
        path = route.path
    logger.info(
        "%s %s status=%s duration_ms=%.1f",
        request.method,
        path,
        response.status_code,
        (time.monotonic() - started) * 1000,
    )
    if request.url.path.startswith("/auth/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(IntegrityError)
async def integrity_error(request: Request, error: IntegrityError):
    logger.warning("Database constraint conflict")
    return JSONResponse(
        status_code=409, content={"detail": "Operation conflicts with existing data"}
    )


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, error: SQLAlchemyError):
    logger.error("Database operation failed: %s", type(error).__name__)
    return JSONResponse(status_code=503, content={"detail": "Database temporarily unavailable"})


@app.get("/", tags=["Health"])
def root():
    return {"name": "SupportDesk", "status": "ok"}


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "healthy"}
