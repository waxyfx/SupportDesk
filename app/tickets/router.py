from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from . import service
from .schemas import TicketCreate, TicketRead, TicketStatusUpdate

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def add_tickets(ticket: TicketCreate, db: Session = Depends(get_db)):
    return service.create_ticket(db, ticket.model_dump())


@router.get("", response_model=list[TicketRead])
def get_all_tickets(db: Session = Depends(get_db)):
    return service.get_all_tickets(db)


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = service.get_ticket_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.put("/{ticket_id}", response_model=TicketRead)
def update_ticket(ticket_id: int, ticket: TicketCreate, db: Session = Depends(get_db)):
    updated_ticket = service.update_ticket(db, ticket_id, ticket.model_dump())
    if updated_ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return updated_ticket


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status(ticket_id: int, data: TicketStatusUpdate, db: Session = Depends(get_db)):
    ticket = service.update_ticket_status(db, ticket_id, data.status.value)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    deleted_ticket = service.delete_ticket(db, ticket_id)
    if deleted_ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
