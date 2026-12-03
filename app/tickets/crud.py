from sqlalchemy import select
from .models import Ticket
from sqlalchemy.orm import Session

def get_ticket(db , ticket_id):
    query = select(Ticket).where(Ticket.id == ticket_id)
    result_execute = db.execute(query)
    ticket = result_execute.scalar_one_or_none()
    return ticket

def get_all_tickets(db):
    query = select(Ticket).order_by(Ticket.id)
    result_execute = db.execute(query)
    tickets = result_execute.scalars().all()
    return tickets

def create_ticket(db: Session ,title: str, description: str):
    ticket = Ticket(title=title, description=description)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

def update_ticket(db: Session ,ticket_id: int, title: str, description: str):
    ticket = db.get(Ticket , ticket_id)
    if ticket is None:
        return None
    ticket.title = title
    ticket.description = description

    db.commit()
    db.refresh(ticket)
    return ticket

def delete_ticket(db: Session ,ticket_id: int):
    ticket = db.get(Ticket , ticket_id)
    if ticket is None:
        return None

    db.delete(ticket)
    db.commit()
    return ticket


