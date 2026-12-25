from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.comments.router import router as comments_router
from app.database import Base, engine
from app.tickets.router import router as tickets_router
from app.users.router import router as users_router

# Import models before create_all so SQLAlchemy knows every table.
from app.comments.models import Comment
from app.tickets.models import Ticket
from app.users.models import User


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="SupportDesk API",
    version="0.2.0",
    description="Simple CRUD backend for users, tickets and comments",
    lifespan=lifespan,
)
app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(comments_router)


@app.get("/", tags=["Health"])
def root():
    return {"name": "SupportDesk", "status": "ok"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}

# Original version (disabled)
# from fastapi import FastAPI
# from app.tickets.router import router
# from app.database import Base, engine
# from app.tickets.models import Ticket
# from app.auth.router import router as register_router
#
#
# app = FastAPI()
# app.include_router(router)
# app.include_router(register_router)  
#
# @app.get("/")
# def root():
#     return {"message": "SupportDesk is work"}
