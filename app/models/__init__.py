"""
Database models for Debate Arena.
Import all models here for Alembic to detect them.
"""
from app.models.debate_session import DebateSession
from app.models.debate_turn import DebateTurn
from app.models.debate_summary import DebateSummary

__all__ = [
    "DebateSession",
    "DebateTurn",
    "DebateSummary",
]
