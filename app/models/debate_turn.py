"""
DebateTurn model representing individual turns in a debate.
"""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.utils.time import utc_now

if TYPE_CHECKING:
    from app.models.debate_session import DebateSession


class DebateTurn(Base):
    """Model for individual debate turns."""

    __tablename__ = "debate_turns"
    __table_args__ = (
        Index("ix_debate_turns_session_round_side", "session_id", "round_number", "side"),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("debate_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    side: Mapped[str] = mapped_column(
        SQLEnum("advocate", "skeptic", name="debate_side"),
        nullable=False,
    )
    role: Mapped[str] = mapped_column(
        SQLEnum("opening", "rebuttal", "closing", name="turn_role"),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    # Relationships
    session: Mapped["DebateSession"] = relationship(
        "DebateSession",
        back_populates="turns",
    )

    def __repr__(self) -> str:
        return f"<DebateTurn(id={self.id}, round={self.round_number}, side={self.side}, role={self.role})>"
