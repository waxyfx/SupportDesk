from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.history.models import TicketHistory
from app.tickets import crud
from app.tickets.schemas import TicketCreate
from app.users.models import User


def get_ticket(db: Session, ticket_id: int, user: User, lock: bool = False):
    ticket = crud.get_ticket(db, ticket_id, lock)
    if ticket is None:
        raise HTTPException(404, "Ticket not found")
    allowed = user.role == "admin" or ticket.owner_id == user.id
    if user.role == "agent" and ticket.assignee_id == user.id:
        allowed = True
    if not allowed:
        raise HTTPException(404, "Ticket not found")
    return ticket


def create_ticket(db: Session, data: TicketCreate, user: User):
    ticket = crud.create_ticket(db, data.title, data.description, user.id, data.priority.value)
    db.add(
        TicketHistory(
            ticket_id=ticket.id, actor_id=user.id, field="created", new_value=ticket.title
        )
    )
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket(db: Session, ticket_id: int, values: dict, user: User):
    ticket = get_ticket(db, ticket_id, user, lock=True)
    for field, value in values.items():
        if hasattr(value, "value"):
            value = value.value
            values[field] = value
        previous_value = getattr(ticket, field)
        if previous_value != value:
            old_text = None
            new_text = None
            if previous_value is not None:
                old_text = str(previous_value)
            if value is not None:
                new_text = str(value)
            db.add(
                TicketHistory(
                    ticket_id=ticket.id,
                    actor_id=user.id,
                    field=field,
                    old_value=old_text,
                    new_value=new_text,
                )
            )
    crud.update_ticket(db, ticket, values)
    db.commit()
    db.refresh(ticket)
    return ticket


def change_status(db: Session, ticket_id: int, new_status: str, user: User):
    ticket = get_ticket(db, ticket_id, user, lock=True)
    if user.role == "client":
        raise HTTPException(403, "Only staff can change ticket status")
    transitions = {
        "open": ["in_progress", "closed"],
        "in_progress": ["open", "resolved", "closed"],
        "resolved": ["in_progress", "closed"],
        "closed": ["open"],
    }
    if new_status != ticket.status and new_status not in transitions[ticket.status]:
        raise HTTPException(409, "Invalid status transition")
    return update_ticket(db, ticket_id, {"status": new_status}, user)


def assign_ticket(db: Session, ticket_id: int, assignee_id: int | None, user: User):
    if user.role != "admin":
        raise HTTPException(403, "Only administrators can assign tickets")
    get_ticket(db, ticket_id, user, lock=True)
    if assignee_id is not None:
        assignee = db.get(User, assignee_id)
        if assignee is None or not assignee.is_active or assignee.role not in ["agent", "admin"]:
            raise HTTPException(422, "Assignee must be an active agent or administrator")
    return update_ticket(db, ticket_id, {"assignee_id": assignee_id}, user)


def delete_ticket(db: Session, ticket_id: int, user: User):
    ticket = get_ticket(db, ticket_id, user, lock=True)
    if user.role != "admin" and ticket.owner_id != user.id:
        raise HTTPException(403, "Only owner or administrator can delete a ticket")
    crud.delete_ticket(db, ticket)
    db.commit()


def get_history(db: Session, ticket_id: int, user: User, limit: int, offset: int):
    get_ticket(db, ticket_id, user)
    query = select(TicketHistory).where(TicketHistory.ticket_id == ticket_id)
    return db.scalars(query.order_by(TicketHistory.id).limit(limit).offset(offset)).all()
