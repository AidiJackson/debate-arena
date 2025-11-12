"""
Debate Engine service for orchestrating AI-vs-AI debates.
"""
from typing import Any

from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.debate_session import DebateSession
from app.models.debate_turn import DebateTurn
from app.models.debate_summary import DebateSummary
from app.schemas.debate import DebateRunRequest, DebateResummariseRequest
from app.services.llm_client import LLMClient
from app.utils.errors import DebateEngineError

logger = get_logger(__name__)


class DebateEngine:
    """
    Orchestrates AI-vs-AI debates using LLM.
    Generates debate turns and judge summaries.
    """

    def __init__(self, llm_client: LLMClient, db: Session):
        """Initialize debate engine."""
        self.llm = llm_client
        self.db = db

    async def run_debate(self, request: DebateRunRequest, session: DebateSession) -> None:
        """
        Run a complete debate: generate turns and summary.

        Args:
            request: Debate run request parameters
            session: Database session object to populate

        Raises:
            DebateEngineError: If debate generation fails
        """
        try:
            logger.info(f"Starting debate for session {session.id}")

            # Update session status
            session.status = "running"
            self.db.commit()

            # Generate debate turns
            turns_data = await self._generate_debate_turns(request, session)

            # Save turns to database
            for turn_data in turns_data:
                turn = DebateTurn(
                    session_id=session.id,
                    round_number=turn_data["round_number"],
                    side=turn_data["side"],
                    role=turn_data["role"],
                    content=turn_data["content"],
                )
                self.db.add(turn)

            self.db.commit()
            logger.info(f"Generated {len(turns_data)} debate turns")

            # Generate summary
            summary_data = await self._generate_summary(request, session, turns_data)

            # Save summary to database
            summary = DebateSummary(
                session_id=session.id,
                winner=summary_data["winner"],
                judge_rationale=summary_data["judge_rationale"],
                key_points_for=summary_data["key_points_for"],
                key_points_against=summary_data["key_points_against"],
                recommended_stance=summary_data["recommended_stance"],
                suggested_lines=summary_data["suggested_lines"],
            )
            self.db.add(summary)

            # Mark session as completed
            session.status = "completed"
            self.db.commit()

            logger.info(f"Debate completed successfully for session {session.id}")

        except Exception as e:
            logger.error(f"Debate generation failed: {e}")
            session.status = "failed"
            self.db.commit()
            raise DebateEngineError(f"Failed to run debate: {e}")

    async def _generate_debate_turns(
        self, request: DebateRunRequest, session: DebateSession
    ) -> list[dict[str, Any]]:
        """
        Generate all debate turns using LLM.

        Returns:
            List of turn dictionaries with structure:
            {
                "round_number": int,
                "side": "advocate" | "skeptic",
                "role": "opening" | "rebuttal" | "closing",
                "content": str
            }
        """
        logger.info(f"Generating debate turns for {request.rounds} rounds")

        # Build system prompt
        system_prompt = self._build_system_prompt(request)

        # Build user prompt for generating turns
        user_prompt = self._build_turns_prompt(request)

        # Get LLM response
        response = await self.llm.complete_json(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.8,
            max_tokens=4000,
        )

        # Parse and validate turns
        turns = response.get("turns", [])
        if not turns:
            raise DebateEngineError("LLM returned no debate turns")

        logger.info(f"LLM generated {len(turns)} turns")
        return turns

    async def _generate_summary(
        self, request: DebateRunRequest, session: DebateSession, turns_data: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """
        Generate judge summary based on debate turns.

        Returns:
            Summary dictionary with structure:
            {
                "winner": "advocate" | "skeptic" | "balanced",
                "judge_rationale": str,
                "key_points_for": list[str],
                "key_points_against": list[str],
                "recommended_stance": str,
                "suggested_lines": list[str]
            }
        """
        logger.info("Generating debate summary")

        # Build summary prompt
        summary_prompt = self._build_summary_prompt(request, turns_data)

        # Get LLM response
        response = await self.llm.complete_json(
            prompt=summary_prompt,
            system_prompt="You are an expert debate judge providing objective analysis.",
            temperature=0.7,
            max_tokens=2000,
        )

        # Validate summary structure
        required_fields = [
            "winner",
            "judge_rationale",
            "key_points_for",
            "key_points_against",
            "recommended_stance",
            "suggested_lines",
        ]
        for field in required_fields:
            if field not in response:
                raise DebateEngineError(f"Summary missing required field: {field}")

        logger.info(f"Summary generated, winner: {response['winner']}")
        return response

    def _build_system_prompt(self, request: DebateRunRequest) -> str:
        """Build system prompt for debate generation."""
        length_guidance = (
            "Keep each turn concise (2-3 paragraphs max)."
            if request.debate_length == "short"
            else "Each turn should be substantial (3-5 paragraphs)."
        )

        tone_guidance = {
            "calm": "Maintain a calm, rational tone. Focus on facts and logic.",
            "balanced": "Use a balanced, professional tone. Mix emotion with logic appropriately.",
            "aggressive": "Use a more passionate, persuasive tone. Be assertive but not rude.",
        }

        frame_context = {
            "business_decision": "This is a business decision scenario. Consider ROI, risk, stakeholder impact.",
            "negotiation": "This is a negotiation scenario. Consider leverage, alternatives, relationships.",
            "email_response": "This is about crafting an email response. Consider tone, professionalism, outcomes.",
            "general_fun": "This is a general debate for exploration and learning.",
        }

        return f"""You are orchestrating an AI-vs-AI debate with two participants:
- ADVOCATE: Argues in favor of the proposition
- SKEPTIC: Argues against the proposition

Context: {frame_context.get(request.frame, frame_context['general_fun'])}
Target Audience: {request.target_audience}
Tone: {tone_guidance.get(request.tone, tone_guidance['balanced'])}
Length: {length_guidance}

The debate will have {request.rounds} rounds. Each round has both sides presenting arguments.
Round 1: Opening statements from both sides
Round 2: Rebuttals addressing each other's arguments
Round 3: Closing arguments synthesizing the debate

Generate engaging, substantive arguments that genuinely explore both sides of the issue.
"""

    def _build_turns_prompt(self, request: DebateRunRequest) -> str:
        """Build user prompt for generating debate turns."""
        return f"""Generate a complete {request.rounds}-round debate on the following topic:

TOPIC: {request.topic}

Return a JSON object with this exact structure:
{{
  "turns": [
    {{
      "round_number": 1,
      "side": "advocate",
      "role": "opening",
      "content": "Detailed opening argument supporting the proposition..."
    }},
    {{
      "round_number": 1,
      "side": "skeptic",
      "role": "opening",
      "content": "Detailed opening argument against the proposition..."
    }},
    {{
      "round_number": 2,
      "side": "advocate",
      "role": "rebuttal",
      "content": "Rebuttal to skeptic's opening, reinforcing advocate position..."
    }},
    {{
      "round_number": 2,
      "side": "skeptic",
      "role": "rebuttal",
      "content": "Rebuttal to advocate's opening, reinforcing skeptic position..."
    }},
    {{
      "round_number": 3,
      "side": "advocate",
      "role": "closing",
      "content": "Closing argument synthesizing advocate's case..."
    }},
    {{
      "round_number": 3,
      "side": "skeptic",
      "role": "closing",
      "content": "Closing argument synthesizing skeptic's case..."
    }}
  ]
}}

Generate exactly {request.rounds * 2} turns (2 per round).
"""

    def _build_summary_prompt(
        self, request: DebateRunRequest, turns_data: list[dict[str, Any]]
    ) -> str:
        """Build prompt for generating debate summary."""
        # Format turns for context
        turns_text = ""
        for turn in turns_data:
            turns_text += f"\n\n[Round {turn['round_number']} - {turn['side'].upper()} - {turn['role']}]\n{turn['content']}"

        return f"""As an expert debate judge, analyze this debate and provide a comprehensive summary.

TOPIC: {request.topic}
TARGET AUDIENCE: {request.target_audience}

DEBATE TRANSCRIPT:{turns_text}

Provide your analysis in this exact JSON format:
{{
  "winner": "advocate" | "skeptic" | "balanced",
  "judge_rationale": "2-3 paragraph explanation of your decision, analyzing argument quality, evidence, and persuasiveness",
  "key_points_for": ["Key point 1 supporting advocate", "Key point 2 supporting advocate", "Key point 3 supporting advocate"],
  "key_points_against": ["Key point 1 supporting skeptic", "Key point 2 supporting skeptic", "Key point 3 supporting skeptic"],
  "recommended_stance": "Based on this debate, here's what I recommend the user do and why (2-3 sentences)",
  "suggested_lines": [
    "You might say: [specific line user can use]",
    "Another approach: [specific line user can use]",
    "Consider stating: [specific line user can use]"
  ]
}}

Provide 3-5 key points for each side and 3-5 suggested lines.
Be specific and actionable in your recommendations.
"""

    async def regenerate_summary(
        self,
        session: DebateSession,
        request: DebateResummariseRequest | None = None,
    ) -> DebateSummary:
        """
        Regenerate summary for an existing debate with optional parameter overrides.

        Args:
            session: Existing debate session with turns
            request: Optional parameters to override (target_audience, tone)

        Returns:
            New DebateSummary object

        Raises:
            DebateEngineError: If summary generation fails
        """
        logger.info(f"Regenerating summary for session {session.id}")

        # Get existing turns
        turns = session.turns
        if not turns:
            raise DebateEngineError("Cannot generate summary: no turns found")

        # Convert turns to dict format
        turns_data = [
            {
                "round_number": turn.round_number,
                "side": turn.side,
                "role": turn.role,
                "content": turn.content,
            }
            for turn in turns
        ]

        # Build modified request if overrides provided
        original_request = DebateRunRequest(
            user_ref=session.user_ref,
            topic=session.topic,
            frame=session.frame,  # type: ignore
            rounds=session.rounds,
            target_audience=session.target_audience,  # type: ignore
            tone=session.tone,  # type: ignore
            debate_length=session.debate_length,  # type: ignore
        )

        if request:
            if request.target_audience:
                original_request.target_audience = request.target_audience
            if request.tone:
                original_request.tone = request.tone

        # Delete old summary if exists
        if session.summary:
            self.db.delete(session.summary)
            self.db.flush()  # Flush deletion before adding new record

        # Generate new summary
        summary_data = await self._generate_summary(original_request, session, turns_data)

        # Create new summary
        summary = DebateSummary(
            session_id=session.id,
            winner=summary_data["winner"],
            judge_rationale=summary_data["judge_rationale"],
            key_points_for=summary_data["key_points_for"],
            key_points_against=summary_data["key_points_against"],
            recommended_stance=summary_data["recommended_stance"],
            suggested_lines=summary_data["suggested_lines"],
        )
        self.db.add(summary)
        self.db.commit()
        self.db.refresh(summary)

        logger.info(f"Summary regenerated successfully for session {session.id}")
        return summary
