from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.tickets.models import Ticket
from app.users.models import User


def get_ticket(db: Session, ticket_id: int, lock: bool = False):
    query = select(Ticket).where(Ticket.id == ticket_id)
    if lock:
        query = query.with_for_update()
    return db.scalar(query)


def get_all_tickets(
    db: Session, user: User, owner_id, status, assignee_id, priority, limit, offset
):
    query = select(Ticket)
    if user.role == "client":
        query = query.where(Ticket.owner_id == user.id)
    elif user.role == "agent":
        query = query.where(or_(Ticket.owner_id == user.id, Ticket.assignee_id == user.id))
    if owner_id is not None:
        query = query.where(Ticket.owner_id == owner_id)
    if status is not None:
        query = query.where(Ticket.status == status)
    if assignee_id is not None:
        query = query.where(Ticket.assignee_id == assignee_id)
    if priority is not None:
        query = query.where(Ticket.priority == priority)
    query = query.order_by(Ticket.id.desc()).limit(limit).offset(offset)
    return db.scalars(query).all()


def create_ticket(db: Session, title: str, description: str, owner_id: int, priority: str):
    ticket = Ticket(title=title, description=description, owner_id=owner_id, priority=priority)
    db.add(ticket)
    db.flush()
    return ticket


def update_ticket(db: Session, ticket: Ticket, values: dict):
    for field, value in values.items():
        setattr(ticket, field, value)
    db.flush()
    return ticket


def delete_ticket(db: Session, ticket: Ticket):
    db.delete(ticket)
    db.flush()
