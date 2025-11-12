"""
Health check schemas.
"""
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str = Field(default="ok", description="Service status")
    service: str = Field(description="Service name")
    version: str = Field(description="Service version")

    model_config = {"json_schema_extra": {"example": {"status": "ok", "service": "debate-arena", "version": "0.1.0"}}}
