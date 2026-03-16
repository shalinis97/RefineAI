"""
LLM Service — abstraction layer for LLM calls.
Uses the openai package directly (avoids langchain-openai/Python 3.12 incompatibilities).
OpenAI is primary; Anthropic is optional fallback.
Falls back to demo mode if no API key is set.
"""
import os
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class LLMService:
    """
    Calls OpenAI (primary) or Anthropic (fallback) directly.
    Uses the raw openai / anthropic SDKs — no langchain_openai wrapper.
    """

    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY", "")
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o")
        self.anthropic_model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
        self.demo_mode = os.getenv("DEMO_MODE", "false").lower() == "true"

        self._openai_client = None
        self._anthropic_client = None

        if not self.demo_mode:
            self._init_clients()

    def _init_clients(self):
        if self.openai_key and self.openai_key not in ("", "your_openai_api_key_here"):
            try:
                from openai import OpenAI
                self._openai_client = OpenAI(api_key=self.openai_key)
                logger.info(f"OpenAI client initialised — model: {self.openai_model}")
            except Exception as e:
                logger.warning(f"Failed to init OpenAI client: {e}")

        if self.anthropic_key and self.anthropic_key not in ("", "your_anthropic_api_key_here"):
            try:
                import anthropic
                self._anthropic_client = anthropic.Anthropic(api_key=self.anthropic_key)
                logger.info(f"Anthropic client initialised — model: {self.anthropic_model}")
            except Exception as e:
                logger.warning(f"Failed to init Anthropic client: {e}")

    @property
    def is_demo_mode(self) -> bool:
        return self.demo_mode or (self._openai_client is None and self._anthropic_client is None)

    @property
    def active_provider(self) -> str:
        if self._openai_client:
            return f"openai/{self.openai_model}"
        if self._anthropic_client:
            return f"anthropic/{self.anthropic_model}"
        return "demo"

    def invoke_sync(self, system_prompt: str, user_message: str) -> str:
        """Call the LLM synchronously and return the response text."""
        if self.is_demo_mode:
            raise RuntimeError("No LLM client — using demo mode fallback")

        if self._openai_client:
            response = self._openai_client.chat.completions.create(
                model=self.openai_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                max_tokens=2048,
                temperature=0.3,
            )
            return response.choices[0].message.content

        if self._anthropic_client:
            response = self._anthropic_client.messages.create(
                model=self.anthropic_model,
                max_tokens=2048,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            )
            return response.content[0].text

        raise RuntimeError("No LLM client available")

    async def invoke(self, system_prompt: str, user_message: str) -> str:
        """Async version — runs invoke_sync in a thread pool."""
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.invoke_sync, system_prompt, user_message)


# Singleton
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
