from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Ticket


def get_ticket(db: Session, ticket_id: int):
    query = select(Ticket).where(Ticket.id == ticket_id)
    result_execute = db.execute(query)
    ticket = result_execute.scalar_one_or_none()
    return ticket


def get_all_tickets(db: Session, *, owner_id=None, status=None, assignee_id=None):
    query = select(Ticket)
    if owner_id is not None: query = query.where(Ticket.owner_id == owner_id)
    if status is not None: query = query.where(Ticket.status == status)
    if assignee_id is not None: query = query.where(Ticket.assignee_id == assignee_id)
    query = query.order_by(Ticket.id.desc())
    result_execute = db.execute(query)
    tickets = result_execute.scalars().all()
    return tickets


def create_ticket(db: Session, title: str, description: str, owner_id: int):
    ticket = Ticket(title=title, description=description, owner_id=owner_id)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket(db: Session, ticket_id: int, values: dict):
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        return None

    for field, value in values.items(): setattr(ticket, field, value)
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket_status(db: Session, ticket_id: int, status: str):
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        return None

    ticket.status = status
    db.commit()
    db.refresh(ticket)
    return ticket


def delete_ticket(db: Session, ticket_id: int):
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        return None

    db.delete(ticket)
    db.commit()
    return ticket

# Original version (disabled)
# from sqlalchemy import select
# from sqlalchemy.orm import Session
#
# from .models import Ticket
#
#
# def get_ticket(db: Session, ticket_id: int):
#     query = select(Ticket).where(Ticket.id == ticket_id)
#     result_execute = db.execute(query)
#     ticket = result_execute.scalar_one_or_none()
#     return ticket
#
#
# def get_all_tickets(db: Session):
#     query = select(Ticket).order_by(Ticket.id)
#     result_execute = db.execute(query)
#     tickets = result_execute.scalars().all()
#     return tickets
#
#
# def create_ticket(db: Session, title: str, description: str):
#     ticket = Ticket(title=title, description=description)
#     db.add(ticket)
#     db.commit()
#     db.refresh(ticket)
#     return ticket
#
#
# def update_ticket(db: Session, ticket_id: int, title: str, description: str):
#     ticket = db.get(Ticket, ticket_id)
#     if ticket is None:
#         return None
#
#     ticket.title = title
#     ticket.description = description
#     db.commit()
#     db.refresh(ticket)
#     return ticket
#
#
# def update_ticket_status(db: Session, ticket_id: int, status: str):
#     ticket = db.get(Ticket, ticket_id)
#     if ticket is None:
#         return None
#
#     ticket.status = status
#     db.commit()
#     db.refresh(ticket)
#     return ticket
#
#
# def delete_ticket(db: Session, ticket_id: int):
#     ticket = db.get(Ticket, ticket_id)
#     if ticket is None:
#         return None
#
#     db.delete(ticket)
#     db.commit()
#     return ticket
