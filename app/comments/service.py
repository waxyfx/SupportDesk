from sqlalchemy.orm import Session

from . import crud
from .models import Comment


def create(db: Session, ticket_id: int, author_id: int, body: str):
    return crud.create_comment(db, ticket_id, author_id, body)

def list_for_ticket(db: Session, ticket_id: int):
    return crud.get_ticket_comments(db, ticket_id)

def get(db: Session, comment_id: int):
    return crud.get_comment(db, comment_id)

def update(db: Session, comment: Comment, body: str):
    return crud.update_comment(db, comment, body)

def delete(db: Session, comment: Comment):
    crud.delete_comment(db, comment)
