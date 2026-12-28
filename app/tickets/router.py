from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.enums import TicketPriority, TicketStatus
from app.history.schemas import HistoryRead
from app.tickets import crud, service
from app.tickets.schemas import (
    TicketAssign,
    TicketCreate,
    TicketRead,
    TicketStatusUpdate,
    TicketUpdate,
)
from app.users.models import User

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post("", response_model=TicketRead, status_code=201)
def create_ticket(
    data: TicketCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.create_ticket(db, data, user)


@router.get("", response_model=list[TicketRead])
def list_tickets(
    ticket_status: TicketStatus | None = Query(None, alias="status"),
    priority: TicketPriority | None = None,
    owner_id: int | None = Query(None, gt=0),
    assignee_id: int | None = Query(None, gt=0),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return crud.get_all_tickets(
        db, user, owner_id, ticket_status, assignee_id, priority, limit, offset
    )


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.get_ticket(db, ticket_id, user)


@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.update_ticket(db, ticket_id, data.model_dump(exclude_unset=True), user)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def change_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.change_status(db, ticket_id, data.status.value, user)


@router.patch("/{ticket_id}/assignee", response_model=TicketRead)
def assign_ticket(
    ticket_id: int,
    data: TicketAssign,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.assign_ticket(db, ticket_id, data.assignee_id, user)


@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(
    ticket_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    service.delete_ticket(db, ticket_id, user)
    return Response(status_code=204)


@router.get("/{ticket_id}/history", response_model=list[HistoryRead])
def history(
    ticket_id: int,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.get_history(db, ticket_id, user, limit, offset)
