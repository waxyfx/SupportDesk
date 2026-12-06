from fastapi import FastAPI
from app.tickets.router import router
from app.database import Base, engine
from app.tickets.models import Ticket
from app.auth.router import router as register_router


app = FastAPI()
app.include_router(router)
app.include_router(register_router)  

@app.get("/")
def root():
    return {"message": "SupportDesk is work"}