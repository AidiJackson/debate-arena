"""
Debate-related Pydantic schemas for request/response validation.
"""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


# Enums as Literals
DebateFrame = Literal["business_decision", "negotiation", "email_response", "general_fun"]
TargetAudience = Literal["client", "partner", "investor", "general"]
DebateTone = Literal["calm", "balanced", "aggressive"]
DebateLength = Literal["short", "standard"]
DebateStatus = Literal["created", "running", "completed", "failed"]
DebateSide = Literal["advocate", "skeptic"]
TurnRole = Literal["opening", "rebuttal", "closing"]
DebateWinner = Literal["advocate", "skeptic", "balanced"]


# Request Schemas
class DebateRunRequest(BaseModel):
    """Request schema for running a debate."""

    user_ref: str = Field(..., description="User reference ID from QuillConnect", min_length=1, max_length=255)
    topic: str = Field(..., description="Debate topic or scenario", min_length=1, max_length=2000)
    frame: DebateFrame = Field(default="general_fun", description="Context frame for the debate")
    rounds: int = Field(default=3, ge=1, le=5, description="Number of debate rounds")
    target_audience: TargetAudience = Field(default="general", description="Target audience for the debate")
    tone: DebateTone = Field(default="balanced", description="Tone of the debate")
    debate_length: DebateLength = Field(default="standard", description="Length of debate responses")

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_ref": "user_123",
                "topic": "Should I offer a 20% discount to close this client?",
                "frame": "business_decision",
                "rounds": 3,
                "target_audience": "client",
                "tone": "balanced",
                "debate_length": "standard",
            }
        }
    }


class DebateResummariseRequest(BaseModel):
    """Request schema for re-summarizing a debate with different parameters."""

    target_audience: TargetAudience | None = Field(
        default=None, description="Override target audience for summary"
    )
    tone: DebateTone | None = Field(default=None, description="Override tone for summary")


# Response Schemas
class DebateSessionResponse(BaseModel):
    """Response schema for debate session metadata."""

    id: str = Field(..., description="Unique session identifier")
    topic: str = Field(..., description="Debate topic")
    frame: str = Field(..., description="Debate frame")
    rounds: int = Field(..., description="Number of rounds")
    target_audience: str = Field(..., description="Target audience")
    tone: str = Field(..., description="Debate tone")
    debate_length: str = Field(..., description="Debate length")
    status: str = Field(..., description="Current status")
    created_at: datetime = Field(..., description="Creation timestamp")

    model_config = {"from_attributes": True}


class ParticipantResponse(BaseModel):
    """Response schema for debate participants."""

    side: DebateSide = Field(..., description="Side of the debate")
    label: str = Field(..., description="Display label")


class DebateTurnResponse(BaseModel):
    """Response schema for individual debate turns."""

    id: str = Field(..., description="Unique turn identifier")
    round_number: int = Field(..., description="Round number")
    side: str = Field(..., description="Side (advocate/skeptic)")
    role: str = Field(..., description="Role in round (opening/rebuttal/closing)")
    content: str = Field(..., description="Turn content")

    model_config = {"from_attributes": True}


class DebateSummaryResponse(BaseModel):
    """Response schema for debate summary."""

    winner: str = Field(..., description="Winner of the debate")
    judge_rationale: str = Field(..., description="Judge's rationale for decision")
    key_points_for: list[str] = Field(..., description="Key points for the advocate")
    key_points_against: list[str] = Field(..., description="Key points for the skeptic")
    recommended_stance: str = Field(..., description="Recommended stance for user")
    suggested_lines: list[str] = Field(..., description="Suggested lines user can use")

    model_config = {"from_attributes": True}


class DebateRunResponse(BaseModel):
    """Complete response schema for debate run endpoint."""

    session: DebateSessionResponse = Field(..., description="Session metadata")
    participants: list[ParticipantResponse] = Field(..., description="Debate participants")
    turns: list[DebateTurnResponse] = Field(..., description="All debate turns")
    summary: DebateSummaryResponse = Field(..., description="Debate summary")

    model_config = {
        "json_schema_extra": {
            "example": {
                "session": {
                    "id": "deb_abc123",
                    "topic": "Should I offer a 20% discount?",
                    "frame": "business_decision",
                    "rounds": 3,
                    "target_audience": "client",
                    "tone": "balanced",
                    "debate_length": "standard",
                    "status": "completed",
                    "created_at": "2025-11-12T12:00:00Z",
                },
                "participants": [
                    {"side": "advocate", "label": "Advocate"},
                    {"side": "skeptic", "label": "Skeptic"},
                ],
                "turns": [
                    {
                        "id": "turn1",
                        "round_number": 1,
                        "side": "advocate",
                        "role": "opening",
                        "content": "Opening statement...",
                    }
                ],
                "summary": {
                    "winner": "skeptic",
                    "judge_rationale": "The skeptic presented stronger arguments...",
                    "key_points_for": ["Point 1", "Point 2"],
                    "key_points_against": ["Counter 1", "Counter 2"],
                    "recommended_stance": "Consider alternatives before offering discount",
                    "suggested_lines": ["You might say: ...", "Another option is: ..."],
                },
            }
        }
    }
