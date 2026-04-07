import enum

from sqlalchemy import BigInteger, Column, DateTime, Enum, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class TicketStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(BigInteger, primary_key=True, autoincrement=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    status = Column(
        Enum(
            TicketStatus,
            values_callable=lambda obj: [e.value for e in obj],
            native_enum=False,
            length=20,
        ),
        default=TicketStatus.PENDING,
        nullable=False,
        index=True,
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))

    tags = relationship("Tag", secondary="ticket_tags", back_populates="tickets")

    def __repr__(self) -> str:
        return f"<Ticket(id={self.id}, title={self.title!r}, status={self.status})>"
