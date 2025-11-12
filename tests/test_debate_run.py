"""
Tests for debate endpoints.
"""
from typing import Any

import pytest
from fastapi.testclient import TestClient


def test_run_debate_success(client: TestClient, sample_debate_request: dict[str, Any]):
    """Test successful debate run."""
    response = client.post("/debate/run", json=sample_debate_request)

    assert response.status_code == 200

    data = response.json()

    # Check session
    assert "session" in data
    session = data["session"]
    assert session["topic"] == sample_debate_request["topic"]
    assert session["frame"] == sample_debate_request["frame"]
    assert session["rounds"] == sample_debate_request["rounds"]
    assert session["status"] == "completed"
    assert "id" in session

    # Check participants
    assert "participants" in data
    assert len(data["participants"]) == 2
    assert data["participants"][0]["side"] == "advocate"
    assert data["participants"][1]["side"] == "skeptic"

    # Check turns
    assert "turns" in data
    turns = data["turns"]
    assert len(turns) == 6  # 3 rounds × 2 sides
    assert turns[0]["round_number"] == 1
    assert turns[0]["side"] == "advocate"
    assert turns[0]["role"] == "opening"

    # Check summary
    assert "summary" in data
    summary = data["summary"]
    assert "winner" in summary
    assert "judge_rationale" in summary
    assert "key_points_for" in summary
    assert "key_points_against" in summary
    assert "recommended_stance" in summary
    assert "suggested_lines" in summary


def test_run_debate_invalid_request(client: TestClient):
    """Test debate run with invalid request."""
    invalid_request = {
        "user_ref": "test_user",
        "topic": "Test topic",
        "rounds": 100,  # Invalid: exceeds max
    }

    response = client.post("/debate/run", json=invalid_request)
    assert response.status_code == 422  # Validation error


def test_get_debate_success(client: TestClient, sample_debate_request: dict[str, Any]):
    """Test retrieving a debate by ID."""
    # First, create a debate
    create_response = client.post("/debate/run", json=sample_debate_request)
    assert create_response.status_code == 200

    session_id = create_response.json()["session"]["id"]

    # Now retrieve it
    get_response = client.get(f"/debate/{session_id}")
    assert get_response.status_code == 200

    data = get_response.json()
    assert data["session"]["id"] == session_id
    assert "turns" in data
    assert "summary" in data


def test_get_debate_not_found(client: TestClient):
    """Test retrieving a non-existent debate."""
    response = client.get("/debate/nonexistent-id")
    assert response.status_code == 404


def test_resummarise_debate_success(client: TestClient, sample_debate_request: dict[str, Any]):
    """Test regenerating summary for existing debate."""
    # First, create a debate
    create_response = client.post("/debate/run", json=sample_debate_request)
    assert create_response.status_code == 200

    session_id = create_response.json()["session"]["id"]

    # Resummarise with different parameters
    resummarise_request = {
        "target_audience": "investor",
        "tone": "aggressive",
    }

    resummarise_response = client.post(
        f"/debate/{session_id}/resummarise",
        json=resummarise_request,
    )

    assert resummarise_response.status_code == 200

    data = resummarise_response.json()
    assert data["session"]["id"] == session_id
    assert "summary" in data


def test_resummarise_debate_not_found(client: TestClient):
    """Test resummarising a non-existent debate."""
    resummarise_request = {
        "target_audience": "investor",
    }

    response = client.post(
        "/debate/nonexistent-id/resummarise",
        json=resummarise_request,
    )

    assert response.status_code == 404


def test_debate_response_structure(client: TestClient, sample_debate_request: dict[str, Any]):
    """Test that debate response has all required fields."""
    response = client.post("/debate/run", json=sample_debate_request)
    assert response.status_code == 200

    data = response.json()

    # Validate top-level structure
    required_keys = ["session", "participants", "turns", "summary"]
    for key in required_keys:
        assert key in data

    # Validate session structure
    session_keys = [
        "id",
        "topic",
        "frame",
        "rounds",
        "target_audience",
        "tone",
        "debate_length",
        "status",
        "created_at",
    ]
    for key in session_keys:
        assert key in data["session"]

    # Validate turn structure
    turn = data["turns"][0]
    turn_keys = ["id", "round_number", "side", "role", "content"]
    for key in turn_keys:
        assert key in turn

    # Validate summary structure
    summary_keys = [
        "winner",
        "judge_rationale",
        "key_points_for",
        "key_points_against",
        "recommended_stance",
        "suggested_lines",
    ]
    for key in summary_keys:
        assert key in data["summary"]
