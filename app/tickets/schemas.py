from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.enums import TicketPriority, TicketStatus
from app.schemas import InputModel, UpdateModel


class TicketCreate(InputModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    priority: TicketPriority = TicketPriority.MEDIUM


class TicketUpdate(UpdateModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    priority: TicketPriority | None = None


class TicketStatusUpdate(InputModel):
    status: TicketStatus


class TicketAssign(InputModel):
    assignee_id: int | None = Field(gt=0)


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    owner_id: int
    assignee_id: int | None
    created_at: datetime
    updated_at: datetime
