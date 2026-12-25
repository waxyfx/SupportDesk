from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.tickets.crud import get_ticket
from app.users.crud import get_user_by_id
from . import service
from .schemas import CommentCreate, CommentRead, CommentUpdate

router = APIRouter(tags=["Comments"])


def _ticket_exists(db: Session, ticket_id: int):
    if get_ticket(db, ticket_id) is None:
        raise HTTPException(status_code=404, detail="Ticket not found")


@router.post(
    "/tickets/{ticket_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(ticket_id: int, data: CommentCreate, db: Session = Depends(get_db)):
    _ticket_exists(db, ticket_id)
    if get_user_by_id(db, data.author_id) is None:
        raise HTTPException(status_code=422, detail="Author not found")
    return service.create(db, ticket_id, data.author_id, data.body)


@router.get("/tickets/{ticket_id}/comments", response_model=list[CommentRead])
def list_comments(ticket_id: int, db: Session = Depends(get_db)):
    _ticket_exists(db, ticket_id)
    return service.list_for_ticket(db, ticket_id)


@router.get("/comments/{comment_id}", response_model=CommentRead)
def get_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = service.get(db, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment


@router.patch("/comments/{comment_id}", response_model=CommentRead)
def update_comment(comment_id: int, data: CommentUpdate, db: Session = Depends(get_db)):
    comment = service.get(db, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    return service.update(db, comment, data.body)


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = service.get(db, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    service.delete(db, comment)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
