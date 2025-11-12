"""
FastAPI dependencies for dependency injection.
"""
from typing import Generator

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.llm_client import LLMClient, get_llm_client

# Re-export get_db for convenience
__all__ = ["get_db", "get_llm"]


def get_llm() -> LLMClient:
    """Dependency that provides LLM client."""
    return get_llm_client()
