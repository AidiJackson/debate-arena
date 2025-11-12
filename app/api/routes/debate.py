"""
Debate endpoints for running and managing debates.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_llm
from app.core.logging import get_logger
from app.models.debate_session import DebateSession
from app.schemas.debate import (
    DebateRunRequest,
    DebateRunResponse,
    DebateSessionResponse,
    ParticipantResponse,
    DebateTurnResponse,
    DebateSummaryResponse,
    DebateResummariseRequest,
)
from app.services.debate_engine import DebateEngine
from app.services.llm_client import LLMClient
from app.utils.errors import DebateNotFoundError, DebateEngineError

logger = get_logger(__name__)

router = APIRouter(prefix="/debate", tags=["Debate"])


@router.post("/run", response_model=DebateRunResponse, status_code=status.HTTP_200_OK)
async def run_debate(
    request: DebateRunRequest,
    db: Session = Depends(get_db),
    llm: LLMClient = Depends(get_llm),
) -> DebateRunResponse:
    """
    Run a complete AI-vs-AI debate.

    This endpoint:
    1. Creates a debate session
    2. Generates debate turns using LLM
    3. Generates a judge summary
    4. Returns the complete debate transcript and analysis

    Args:
        request: Debate configuration and parameters
        db: Database session
        llm: LLM client

    Returns:
        Complete debate with session, turns, and summary

    Raises:
        HTTPException: If debate generation fails
    """
    try:
        logger.info(f"Starting debate for user {request.user_ref}: {request.topic[:100]}")

        # Create debate session
        session = DebateSession(
            user_ref=request.user_ref,
            topic=request.topic,
            frame=request.frame,
            rounds=request.rounds,
            target_audience=request.target_audience,
            tone=request.tone,
            debate_length=request.debate_length,
            status="created",
        )
        db.add(session)
        db.commit()
        db.refresh(session)

        logger.info(f"Created debate session: {session.id}")

        # Run debate engine
        engine = DebateEngine(llm, db)
        await engine.run_debate(request, session)

        # Refresh to get all related data
        db.refresh(session)

        # Build response
        response = _build_debate_response(session)

        logger.info(f"Debate completed successfully: {session.id}")
        return response

    except DebateEngineError as e:
        logger.error(f"Debate engine error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate debate: {str(e)}",
        )
    except Exception as e:
        logger.error(f"Unexpected error running debate: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )


@router.get("/{session_id}", response_model=DebateRunResponse, status_code=status.HTTP_200_OK)
async def get_debate(
    session_id: str,
    db: Session = Depends(get_db),
) -> DebateRunResponse:
    """
    Get a debate by session ID.

    Retrieves a previously generated debate including all turns and summary.

    Args:
        session_id: Unique session identifier
        db: Database session

    Returns:
        Complete debate with session, turns, and summary

    Raises:
        HTTPException: If debate not found
    """
    try:
        logger.info(f"Fetching debate: {session_id}")

        # Query session with eager loading
        session = db.query(DebateSession).filter(DebateSession.id == session_id).first()

        if not session:
            logger.warning(f"Debate not found: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Debate session not found: {session_id}",
            )

        # Build response
        response = _build_debate_response(session)

        logger.info(f"Retrieved debate: {session_id}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching debate: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve debate: {str(e)}",
        )


@router.post(
    "/{session_id}/resummarise",
    response_model=DebateRunResponse,
    status_code=status.HTTP_200_OK,
)
async def resummarise_debate(
    session_id: str,
    request: DebateResummariseRequest,
    db: Session = Depends(get_db),
    llm: LLMClient = Depends(get_llm),
) -> DebateRunResponse:
    """
    Regenerate summary for an existing debate with optional parameter overrides.

    This allows re-analyzing the same debate with different target audience or tone
    without re-running the entire debate.

    Args:
        session_id: Unique session identifier
        request: Optional overrides for summary generation
        db: Database session
        llm: LLM client

    Returns:
        Complete debate with updated summary

    Raises:
        HTTPException: If debate not found or regeneration fails
    """
    try:
        logger.info(f"Regenerating summary for debate: {session_id}")

        # Get existing session
        session = db.query(DebateSession).filter(DebateSession.id == session_id).first()

        if not session:
            logger.warning(f"Debate not found: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Debate session not found: {session_id}",
            )

        if session.status != "completed":
            logger.warning(f"Cannot resummarise incomplete debate: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot resummarise debate with status: {session.status}",
            )

        # Regenerate summary
        engine = DebateEngine(llm, db)
        await engine.regenerate_summary(session, request)

        # Refresh to get updated data
        db.refresh(session)

        # Build response
        response = _build_debate_response(session)

        logger.info(f"Summary regenerated successfully: {session_id}")
        return response

    except HTTPException:
        raise
    except DebateEngineError as e:
        logger.error(f"Failed to regenerate summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to regenerate summary: {str(e)}",
        )
    except Exception as e:
        logger.error(f"Unexpected error regenerating summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}",
        )


def _build_debate_response(session: DebateSession) -> DebateRunResponse:
    """
    Build DebateRunResponse from database session.

    Args:
        session: DebateSession with loaded turns and summary

    Returns:
        Formatted API response
    """
    # Build session response
    session_response = DebateSessionResponse.model_validate(session)

    # Build participants (static for MVP)
    participants = [
        ParticipantResponse(side="advocate", label="Advocate"),
        ParticipantResponse(side="skeptic", label="Skeptic"),
    ]

    # Build turns response
    turns_response = [DebateTurnResponse.model_validate(turn) for turn in session.turns]

    # Build summary response
    if not session.summary:
        raise ValueError("Session has no summary")

    summary_response = DebateSummaryResponse.model_validate(session.summary)

    return DebateRunResponse(
        session=session_response,
        participants=participants,
        turns=turns_response,
        summary=summary_response,
    )
