"""
Pytest fixtures and configuration for tests.
"""
import pytest
from typing import Generator, Any
from unittest.mock import Mock, AsyncMock

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.llm_client import LLMClient
from app.api.deps import get_llm


# Test database URL (SQLite in-memory)
TEST_DATABASE_URL = "sqlite:///./test_debate.db"


@pytest.fixture(scope="function")
def db_engine():
    """Create a test database engine."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine) -> Generator[Session, None, None]:
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def mock_llm_client() -> Mock:
    """Create a mock LLM client for testing."""
    mock_client = Mock(spec=LLMClient)

    # Mock complete method
    async def mock_complete(*args, **kwargs):
        return "Mock LLM response"

    mock_client.complete = AsyncMock(side_effect=mock_complete)

    # Mock complete_json method with realistic debate data
    async def mock_complete_json(*args, **kwargs):
        prompt = kwargs.get("prompt", "") or (args[0] if args else "")

        # Generate turns (check for the specific JSON schema request in the prompt)
        if '"turns"' in prompt or "Generate a complete" in prompt:
            return {
                "turns": [
                    {
                        "round_number": 1,
                        "side": "advocate",
                        "role": "opening",
                        "content": "I strongly support this proposition because it offers clear benefits...",
                    },
                    {
                        "round_number": 1,
                        "side": "skeptic",
                        "role": "opening",
                        "content": "I must respectfully disagree. There are significant concerns...",
                    },
                    {
                        "round_number": 2,
                        "side": "advocate",
                        "role": "rebuttal",
                        "content": "While the skeptic raises valid points, let me address them...",
                    },
                    {
                        "round_number": 2,
                        "side": "skeptic",
                        "role": "rebuttal",
                        "content": "The advocate's rebuttal doesn't fully address the core issues...",
                    },
                    {
                        "round_number": 3,
                        "side": "advocate",
                        "role": "closing",
                        "content": "In conclusion, the evidence clearly supports this position...",
                    },
                    {
                        "round_number": 3,
                        "side": "skeptic",
                        "role": "closing",
                        "content": "To summarize, the risks outweigh the potential benefits...",
                    },
                ]
            }
        # Generate summary
        else:
            return {
                "winner": "balanced",
                "judge_rationale": "Both sides presented compelling arguments. The advocate made strong points about benefits, while the skeptic raised valid concerns about risks.",
                "key_points_for": [
                    "Strong business case with clear ROI",
                    "Addresses immediate client needs",
                    "Competitive advantage",
                ],
                "key_points_against": [
                    "Significant financial risk",
                    "May set unsustainable precedent",
                    "Uncertain long-term impact",
                ],
                "recommended_stance": "Consider a middle-ground approach that addresses both the opportunities and concerns raised in this debate.",
                "suggested_lines": [
                    "You might say: 'I've carefully considered both the benefits and risks...'",
                    "Another approach: 'Let me propose a modified version that addresses your concerns...'",
                    "Consider stating: 'Based on our analysis, here's what I recommend...'",
                ],
            }

    mock_client.complete_json = AsyncMock(side_effect=mock_complete_json)

    return mock_client


@pytest.fixture(scope="function")
def client(db_session: Session, mock_llm_client: Mock) -> Generator[TestClient, None, None]:
    """Create a test client with dependency overrides."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    def override_get_llm():
        return mock_llm_client

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_llm] = override_get_llm

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_debate_request() -> dict[str, Any]:
    """Sample debate request payload."""
    return {
        "user_ref": "test_user_123",
        "topic": "Should I offer a 20% discount to close this client?",
        "frame": "business_decision",
        "rounds": 3,
        "target_audience": "client",
        "tone": "balanced",
        "debate_length": "standard",
    }
