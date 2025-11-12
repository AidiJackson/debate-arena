"""
DebateSummary model representing the judge's summary of a debate.
"""
import uuid
import json
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator, Text as SQLText

from app.db.base import Base
from app.utils.time import utc_now

if TYPE_CHECKING:
    from app.models.debate_session import DebateSession


class JSONType(TypeDecorator):
    """
    Custom JSON type that works with both PostgreSQL and SQLite.
    Stores as TEXT in SQLite and uses native JSON in PostgreSQL.
    """

    impl = SQLText
    cache_ok = True

    def process_bind_param(self, value: Any, dialect: Any) -> str | None:
        """Convert Python object to JSON string for storage."""
        if value is not None:
            return json.dumps(value)
        return None

    def process_result_value(self, value: str | None, dialect: Any) -> Any:
        """Convert JSON string from database to Python object."""
        if value is not None:
            return json.loads(value)
        return None


class DebateSummary(Base):
    """Model for debate summaries (judge's view)."""

    __tablename__ = "debate_summaries"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("debate_sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    winner: Mapped[str] = mapped_column(
        SQLEnum("advocate", "skeptic", "balanced", name="debate_winner"),
        nullable=False,
    )
    judge_rationale: Mapped[str] = mapped_column(Text, nullable=False)
    key_points_for: Mapped[list[str]] = mapped_column(
        JSONType,
        nullable=False,
        default=list,
    )
    key_points_against: Mapped[list[str]] = mapped_column(
        JSONType,
        nullable=False,
        default=list,
    )
    recommended_stance: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_lines: Mapped[list[str]] = mapped_column(
        JSONType,
        nullable=False,
        default=list,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    # Relationships
    session: Mapped["DebateSession"] = relationship(
        "DebateSession",
        back_populates="summary",
    )

    def __repr__(self) -> str:
        return f"<DebateSummary(id={self.id}, session_id={self.session_id}, winner={self.winner})>"
