"""
Tests for debate Pydantic schemas.
"""
import pytest
from pydantic import ValidationError

from app.schemas.debate import (
    DebateRunRequest,
    DebateResummariseRequest,
    DebateSessionResponse,
    DebateTurnResponse,
    DebateSummaryResponse,
)


def test_debate_run_request_valid():
    """Test DebateRunRequest with valid data."""
    data = {
        "user_ref": "user_123",
        "topic": "Should we implement feature X?",
        "frame": "business_decision",
        "rounds": 3,
        "target_audience": "client",
        "tone": "balanced",
        "debate_length": "standard",
    }

    request = DebateRunRequest(**data)
    assert request.user_ref == "user_123"
    assert request.rounds == 3
    assert request.frame == "business_decision"


def test_debate_run_request_defaults():
    """Test DebateRunRequest uses default values."""
    data = {
        "user_ref": "user_123",
        "topic": "Test topic",
    }

    request = DebateRunRequest(**data)
    assert request.frame == "general_fun"
    assert request.rounds == 3
    assert request.target_audience == "general"
    assert request.tone == "balanced"
    assert request.debate_length == "standard"


def test_debate_run_request_invalid_rounds():
    """Test DebateRunRequest validation for rounds."""
    data = {
        "user_ref": "user_123",
        "topic": "Test topic",
        "rounds": 10,  # Max is 5
    }

    with pytest.raises(ValidationError) as exc_info:
        DebateRunRequest(**data)

    assert "rounds" in str(exc_info.value)


def test_debate_run_request_invalid_frame():
    """Test DebateRunRequest validation for invalid frame."""
    data = {
        "user_ref": "user_123",
        "topic": "Test topic",
        "frame": "invalid_frame",
    }

    with pytest.raises(ValidationError) as exc_info:
        DebateRunRequest(**data)

    assert "frame" in str(exc_info.value)


def test_debate_resummarise_request():
    """Test DebateResummariseRequest with optional fields."""
    # With overrides
    request1 = DebateResummariseRequest(
        target_audience="investor",
        tone="aggressive",
    )
    assert request1.target_audience == "investor"
    assert request1.tone == "aggressive"

    # Without overrides
    request2 = DebateResummariseRequest()
    assert request2.target_audience is None
    assert request2.tone is None


def test_debate_summary_response_structure():
    """Test DebateSummaryResponse validation."""
    data = {
        "winner": "advocate",
        "judge_rationale": "The advocate presented stronger arguments.",
        "key_points_for": ["Point 1", "Point 2"],
        "key_points_against": ["Counter 1", "Counter 2"],
        "recommended_stance": "Proceed with caution.",
        "suggested_lines": ["You might say...", "Consider stating..."],
    }

    summary = DebateSummaryResponse(**data)
    assert summary.winner == "advocate"
    assert len(summary.key_points_for) == 2
    assert len(summary.suggested_lines) == 2
