from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .schemas import TicketCreate
from . import service
from app.database import get_db

router = APIRouter(prefix="/tickets" , tags=["Tickets"])
@router.post("/")
def add_tickets(ticket: TicketCreate, db: Session = Depends(get_db)):
    new_ticket = service.create_ticket(db, ticket.model_dump())
    return new_ticket

@router.get("/{ticket_id}")
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = service.get_ticket_by_id(db, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return ticket

@router.put("/{ticket_id}")
def update_ticket(ticket_id: int, ticket: TicketCreate, db: Session = Depends(get_db)):
    updated_ticket = service.update_ticket(db, ticket_id, ticket.model_dump())
    if updated_ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return updated_ticket

@router.delete("/{ticket_id}")
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    deleted_ticket = service.delete_ticket(db, ticket_id)

    if deleted_ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return {"message": "Ticket deleted successfully"}


@router.get("")
def get_all_tickets(db: Session = Depends(get_db)):
    return service.get_all_ticket(db)