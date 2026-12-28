from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Comment


def create_comment(db: Session, ticket_id: int, author_id: int, body: str):
    comment = Comment(ticket_id=ticket_id, author_id=author_id, body=body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_comment(db: Session, comment_id: int):
    return db.get(Comment, comment_id)


def get_ticket_comments(db: Session, ticket_id: int, limit: int, offset: int):
    query = select(Comment).where(Comment.ticket_id == ticket_id).order_by(Comment.id)
    return db.scalars(query.limit(limit).offset(offset)).all()


def update_comment(db: Session, comment: Comment, body: str):
    comment.body = body
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment: Comment):
    db.delete(comment)
    db.commit()
