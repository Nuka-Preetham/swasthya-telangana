import hashlib
import logging
import time
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Optional, Tuple
from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class GeminiResult:
    text: Optional[str]
    mode: str  # "gemini_rag" or "local_rag_fallback"
    quota_notice: Optional[str] = None


class GeminiFreeTierClient:
    """
    Wrapper around Google Gemini API (Google AI Studio free tier ONLY).
    Enforces local rate limits, caches responses, and falls back gracefully
    when no API key is configured or free quota is exhausted.
    """

    def __init__(self) -> None:
        self._minute_calls: Deque[float] = deque()
        self._daily_calls: Deque[float] = deque()
        self._cache: Dict[str, Tuple[float, str]] = {}
        self._cache_ttl_seconds = 900  # 15 min cache to preserve free quota

    def _prune_windows(self, now: float) -> None:
        while self._minute_calls and now - self._minute_calls[0] > 60:
            self._minute_calls.popleft()
        while self._daily_calls and now - self._daily_calls[0] > 86400:
            self._daily_calls.popleft()

    def generate(self, system_prompt: str, user_prompt: str) -> GeminiResult:
        settings = get_settings()
        api_key = (settings.GEMINI_API_KEY or "").strip()
        if not api_key:
            return GeminiResult(
                text=None,
                mode="local_rag_fallback",
                quota_notice="Gemini API key not configured; using verified PostgreSQL + pgvector local search.",
            )

        cache_key = hashlib.sha256(f"{settings.GEMINI_MODEL}::{system_prompt}::{user_prompt}".encode("utf-8")).hexdigest()
        now = time.time()
        cached = self._cache.get(cache_key)
        if cached and now - cached[0] < self._cache_ttl_seconds:
            return GeminiResult(text=cached[1], mode="gemini_rag")

        self._prune_windows(now)
        if len(self._minute_calls) >= settings.GEMINI_RPM_LIMIT:
            return GeminiResult(
                text=None,
                mode="local_rag_fallback",
                quota_notice="Free-tier per-minute rate limit reached. Showing verified database results directly.",
            )
        if len(self._daily_calls) >= settings.GEMINI_DAILY_LIMIT:
            return GeminiResult(
                text=None,
                mode="local_rag_fallback",
                quota_notice="Free-tier daily AI quota reached. Showing verified database results directly.",
            )

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            self._minute_calls.append(now)
            self._daily_calls.append(now)

            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.2,
                    max_output_tokens=700,
                ),
            )
            text = (response.text or "").strip()
            if not text:
                return GeminiResult(
                    text=None,
                    mode="local_rag_fallback",
                    quota_notice="Empty AI response received; falling back to structured verified results.",
                )
            self._cache[cache_key] = (now, text)
            return GeminiResult(text=text, mode="gemini_rag")
        except Exception as exc:
            err_msg = str(exc)
            lowered = err_msg.lower()
            if "429" in lowered or "quota" in lowered or "resource_exhausted" in lowered or "rate" in lowered:
                notice = (
                    "Google Gemini free-tier quota is temporarily exhausted. "
                    "Verified PostgreSQL + pgvector hospital search remains fully active."
                )
            else:
                notice = "AI narrative generation temporarily unavailable; showing verified database matches."
            logger.warning("Gemini API fallback triggered: %s", err_msg[:200])
            return GeminiResult(text=None, mode="local_rag_fallback", quota_notice=notice)


gemini_client = GeminiFreeTierClient()
