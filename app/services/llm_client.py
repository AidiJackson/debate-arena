"""
LLM client abstraction for interfacing with language model providers.
"""
import json
from typing import Any

from openai import OpenAI

from app.core.config import settings
from app.core.logging import get_logger
from app.utils.errors import LLMProviderError, LLMResponseParsingError

logger = get_logger(__name__)


class LLMClient:
    """
    Abstraction layer for LLM providers.
    Supports OpenAI and OpenRouter with a unified interface.
    """

    def __init__(self) -> None:
        """Initialize the LLM client with configured provider."""
        self.provider = settings.LLM_PROVIDER
        self.model = settings.LLM_MODEL
        self.api_key = settings.LLM_API_KEY
        self.base_url = settings.LLM_BASE_URL

        if not self.api_key:
            logger.warning("LLM_API_KEY not set. LLM functionality will not work.")

        # Initialize OpenAI client (works for both OpenAI and OpenRouter)
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

        logger.info(f"Initialized LLM client: provider={self.provider}, model={self.model}")

    async def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """
        Generate a completion from the LLM.

        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response

        Raises:
            LLMProviderError: If the API call fails
        """
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            logger.debug(f"Calling LLM with {len(messages)} messages")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            content = response.choices[0].message.content
            if content is None:
                raise LLMProviderError("LLM returned empty response")

            logger.debug(f"LLM response received: {len(content)} characters")
            return content

        except Exception as e:
            logger.error(f"LLM completion failed: {e}")
            raise LLMProviderError(f"Failed to get LLM completion: {e}")

    async def complete_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> dict[str, Any]:
        """
        Generate a JSON completion from the LLM.

        Args:
            prompt: User prompt (should instruct LLM to return JSON)
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Parsed JSON response as dictionary

        Raises:
            LLMProviderError: If the API call fails
            LLMResponseParsingError: If response is not valid JSON
        """
        # Enhance prompt to ensure JSON output
        json_prompt = f"{prompt}\n\nIMPORTANT: Return ONLY valid JSON, no other text before or after."

        response_text = await self.complete(
            prompt=json_prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        try:
            # Try to extract JSON from response (in case LLM added text around it)
            response_text = response_text.strip()

            # Find JSON content between curly braces
            start_idx = response_text.find("{")
            end_idx = response_text.rfind("}") + 1

            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON object found in response")

            json_str = response_text[start_idx:end_idx]
            parsed = json.loads(json_str)

            return parsed

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON response: {e}")
            logger.error(f"Raw response: {response_text[:500]}")
            raise LLMResponseParsingError(f"LLM response is not valid JSON: {e}")
        except Exception as e:
            logger.error(f"Unexpected error parsing LLM response: {e}")
            raise LLMResponseParsingError(f"Failed to parse LLM response: {e}")


# Global singleton instance
_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    """Get or create the global LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
