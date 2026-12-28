from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.enums import TicketStatus


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(5000))
    status: Mapped[str] = mapped_column(
        String(20),
        default=TicketStatus.OPEN.value,
        nullable=False,
    )
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    assignee_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    priority: Mapped[str] = mapped_column(
        String(20), 
        default="medium",
        nullable=False
    )

# Original version (disabled)
# from sqlalchemy import String
# from sqlalchemy.orm import Mapped, mapped_column
# from app.database import Base
#
# class Ticket(Base):
#     __tablename__ = "tickets"
#
#     id: Mapped[int] = mapped_column(primary_key=True)
#     title: Mapped[str] = mapped_column(String(200))
#     description: Mapped[str] = mapped_column(String(5000))
#     status: Mapped[str ] = mapped_column(
#         String(20),
#         default="open",
#         nullable=False,
#     )
