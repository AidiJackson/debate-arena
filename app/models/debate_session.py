"""
DebateSession model representing a debate instance.
"""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.utils.time import utc_now

if TYPE_CHECKING:
    from app.models.debate_turn import DebateTurn
    from app.models.debate_summary import DebateSummary


class DebateSession(Base):
    """Model for debate sessions."""

    __tablename__ = "debate_sessions"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_ref: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(2000), nullable=False)
    frame: Mapped[str] = mapped_column(
        SQLEnum(
            "business_decision",
            "negotiation",
            "email_response",
            "general_fun",
            name="debate_frame",
        ),
        nullable=False,
    )
    rounds: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    target_audience: Mapped[str] = mapped_column(
        SQLEnum("client", "partner", "investor", "general", name="target_audience"),
        nullable=False,
        default="general",
    )
    tone: Mapped[str] = mapped_column(
        SQLEnum("calm", "balanced", "aggressive", name="debate_tone"),
        nullable=False,
        default="balanced",
    )
    debate_length: Mapped[str] = mapped_column(
        SQLEnum("short", "standard", name="debate_length"),
        nullable=False,
        default="standard",
    )
    status: Mapped[str] = mapped_column(
        SQLEnum("created", "running", "completed", "failed", name="debate_status"),
        nullable=False,
        default="created",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        onupdate=utc_now,
    )

    # Relationships
    turns: Mapped[list["DebateTurn"]] = relationship(
        "DebateTurn",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="DebateTurn.round_number, DebateTurn.side",
    )
    summary: Mapped["DebateSummary | None"] = relationship(
        "DebateSummary",
        back_populates="session",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<DebateSession(id={self.id}, topic={self.topic[:50]}..., status={self.status})>"
