from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.comments import service
from app.comments.schemas import CommentCreate, CommentRead, CommentUpdate
from app.database import get_db
from app.users.models import User

router = APIRouter(tags=["Comments"])


@router.post("/tickets/{ticket_id}/comments", response_model=CommentRead, status_code=201)
def create_comment(
    ticket_id: int,
    data: CommentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.create(db, ticket_id, user, data.body)


@router.get("/tickets/{ticket_id}/comments", response_model=list[CommentRead])
def list_comments(
    ticket_id: int,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.list_for_ticket(db, ticket_id, user, limit, offset)


@router.get("/comments/{comment_id}", response_model=CommentRead)
def get_comment(
    comment_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return service.get(db, comment_id, user)


@router.patch("/comments/{comment_id}", response_model=CommentRead)
def update_comment(
    comment_id: int,
    data: CommentUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.update(db, comment_id, user, data.body)


@router.delete("/comments/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    service.delete(db, comment_id, user)
    return Response(status_code=204)
