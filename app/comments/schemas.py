from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas import InputModel


class CommentCreate(InputModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    body: str = Field(min_length=1, max_length=5000)


class CommentUpdate(CommentCreate):
    pass


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    author_id: int
    body: str
    created_at: datetime
    updated_at: datetime
