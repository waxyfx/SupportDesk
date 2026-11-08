from sqlalchemy.orm import Session
from app.tickets.models import Ticket

def get_ticket_by_id(db: Session , ticket_id: int):
    ticket = db.get(Ticket , ticket_id)
    return ticket