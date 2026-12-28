from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.comments import crud
from app.tickets.service import get_ticket
from app.users.models import User


def create(db: Session, ticket_id: int, user: User, body: str):
    get_ticket(db, ticket_id, user)
    return crud.create_comment(db, ticket_id, user.id, body)


def list_for_ticket(db: Session, ticket_id: int, user: User, limit: int, offset: int):
    get_ticket(db, ticket_id, user)
    return crud.get_ticket_comments(db, ticket_id, limit, offset)


def get(db: Session, comment_id: int, user: User):
    comment = crud.get_comment(db, comment_id)
    if comment is None:
        raise HTTPException(404, "Comment not found")
    get_ticket(db, comment.ticket_id, user)
    return comment


def update(db: Session, comment_id: int, user: User, body: str):
    comment = get(db, comment_id, user)
    if comment.author_id != user.id and user.role != "admin":
        raise HTTPException(403, "Only author or administrator can edit a comment")
    return crud.update_comment(db, comment, body)


def delete(db: Session, comment_id: int, user: User):
    comment = get(db, comment_id, user)
    if comment.author_id != user.id and user.role != "admin":
        raise HTTPException(403, "Only author or administrator can delete a comment")
    crud.delete_comment(db, comment)
