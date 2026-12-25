from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.enums import TicketStatus
from app.users.crud import get_user_by_id
from . import crud, service
from .schemas import TicketAssign, TicketCreate, TicketRead, TicketStatusUpdate, TicketUpdate

router = APIRouter(prefix="/tickets", tags=["Tickets"])


def _get_ticket(db: Session, ticket_id: int):
    ticket = service.get_ticket_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, db: Session = Depends(get_db)):
    if get_user_by_id(db, data.owner_id) is None:
        raise HTTPException(status_code=422, detail="Owner not found")
    return service.create_ticket(db, data.model_dump())


@router.get("", response_model=list[TicketRead])
def list_tickets(
    ticket_status: TicketStatus | None = Query(None, alias="status"),
    owner_id: int | None = None,
    assignee_id: int | None = None,
    db: Session = Depends(get_db),
):
    return service.get_all_tickets(
        db,
        owner_id=owner_id,
        status=ticket_status.value if ticket_status else None,
        assignee_id=assignee_id,
    )


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    return _get_ticket(db, ticket_id)


@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket(ticket_id: int, data: TicketUpdate, db: Session = Depends(get_db)):
    _get_ticket(db, ticket_id)
    return service.update_ticket(db, ticket_id, data.model_dump(exclude_unset=True))


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def change_status(ticket_id: int, data: TicketStatusUpdate, db: Session = Depends(get_db)):
    _get_ticket(db, ticket_id)
    return service.update_ticket_status(db, ticket_id, data.status.value)


@router.patch("/{ticket_id}/assignee", response_model=TicketRead)
def assign_ticket(ticket_id: int, data: TicketAssign, db: Session = Depends(get_db)):
    _get_ticket(db, ticket_id)
    if data.assignee_id is not None and get_user_by_id(db, data.assignee_id) is None:
        raise HTTPException(status_code=422, detail="Assignee not found")
    return crud.update_ticket(db, ticket_id, {"assignee_id": data.assignee_id})


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    if service.delete_ticket(db, ticket_id) is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# Original version (disabled)
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
#
# from app.database import get_db
#
# from . import service
# from .schemas import TicketCreate, TicketRead, TicketStatusUpdate
#
# router = APIRouter(prefix="/tickets", tags=["Tickets"])
#
#
# @router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
# def add_tickets(ticket: TicketCreate, db: Session = Depends(get_db)):
#     return service.create_ticket(db, ticket.model_dump())
#
#
# @router.get("", response_model=list[TicketRead])
# def get_all_tickets(db: Session = Depends(get_db)):
#     return service.get_all_tickets(db)
#
#
# @router.get("/{ticket_id}", response_model=TicketRead)
# def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
#     ticket = service.get_ticket_by_id(db, ticket_id)
#     if ticket is None:
#         raise HTTPException(status_code=404, detail="Ticket not found")
#     return ticket
#
#
# @router.put("/{ticket_id}", response_model=TicketRead)
# def update_ticket(ticket_id: int, ticket: TicketCreate, db: Session = Depends(get_db)):
#     updated_ticket = service.update_ticket(db, ticket_id, ticket.model_dump())
#     if updated_ticket is None:
#         raise HTTPException(status_code=404, detail="Ticket not found")
#     return updated_ticket
#
#
# @router.patch("/{ticket_id}/status", response_model=TicketRead)
# def update_ticket_status(ticket_id: int, data: TicketStatusUpdate, db: Session = Depends(get_db)):
#     ticket = service.update_ticket_status(db, ticket_id, data.status.value)
#     if ticket is None:
#         raise HTTPException(status_code=404, detail="Ticket not found")
#     return ticket
#
#
# @router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
#     deleted_ticket = service.delete_ticket(db, ticket_id)
#     if deleted_ticket is None:
#         raise HTTPException(status_code=404, detail="Ticket not found")
