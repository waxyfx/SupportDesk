from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


from app.enums import TicketStatus


class TicketCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    owner_id: int = Field(gt=0)


class TicketStatusUpdate(BaseModel):
    status: TicketStatus

class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=5000)

class TicketAssign(BaseModel):
    assignee_id: int | None


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    status: TicketStatus
    owner_id: int
    assignee_id: int | None
    created_at: datetime
    updated_at: datetime

# Original version (disabled)
# from enum import Enum
#
# from pydantic import BaseModel, ConfigDict, Field
#
#
# class TicketStatus(str, Enum):
#     OPEN = "open"
#     IN_PROGRESS = "in_progress"
#     CLOSED = "closed"
#
#
# class TicketCreate(BaseModel):
#     title: str = Field(min_length=1, max_length=200)
#     description: str = Field(min_length=1, max_length=5000)
#
#
# class TicketStatusUpdate(BaseModel):
#     status: TicketStatus
#
#
# class TicketRead(BaseModel):
#     model_config = ConfigDict(from_attributes=True)
#
#     id: int
#     title: str
#     description: str
#     status: TicketStatus
