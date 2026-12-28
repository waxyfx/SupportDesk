from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    actor_id: int | None
    field: str
    old_value: str | None
    new_value: str | None
    created_at: datetime
