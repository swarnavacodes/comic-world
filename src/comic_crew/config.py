"""OpenRouter LLM factory and shared pipeline settings."""

from __future__ import annotations

import os
from typing import Optional

from crewai import LLM
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_PROVIDER = "openrouter"


def _env_model(variable: str, default: str) -> str:
    """Allow per-role model overrides without editing source."""
    return os.getenv(variable, "").strip() or default


STORY_WRITER_MODEL = _env_model(
    "COMIC_CREW_STORY_MODEL", "google/gemma-4-31b-it:free"
)
CHARACTER_DESIGNER_MODEL = _env_model(
    "COMIC_CREW_CHARACTER_MODEL", "google/gemma-4-26b-a4b-it:free"
)
CHARACTER_DIRECTOR_MODEL = _env_model(
    "COMIC_CREW_CHARACTER_DIRECTOR_MODEL", "google/gemma-4-31b-it:free"
)
CINEMATOGRAPHER_MODEL = _env_model(
    "COMIC_CREW_CINEMATOGRAPHER_MODEL", "nvidia/nemotron-3.5-super-vl:free"
)
PANEL_EDITOR_MODEL = _env_model(
    "COMIC_CREW_PANEL_EDITOR_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free"
)
SCENE_CONTINUITY_MODEL = _env_model(
    "COMIC_CREW_CONTINUITY_MODEL", "nvidia/nemotron-3.5-super-vl:free"
)
VISUAL_STORYTELLING_MODEL = _env_model(
    "COMIC_CREW_VISUAL_STORYTELLING_MODEL", "google/gemma-4-26b-a4b-it:free"
)
PROMPT_QA_MODEL = _env_model(
    "COMIC_CREW_PROMPT_QA_MODEL", "baidu/ernie-5.5-flash-preview:free"
)

FALLBACK_MODEL = _env_model("COMIC_CREW_FALLBACK_MODEL", "openrouter/free")

STORY_WRITER_TEMPERATURE = 0.75
CHARACTER_DESIGNER_TEMPERATURE = 0.65
CHARACTER_DIRECTOR_TEMPERATURE = 0.55
CINEMATOGRAPHER_TEMPERATURE = 0.45
PANEL_EDITOR_TEMPERATURE = 0.25
SCENE_CONTINUITY_TEMPERATURE = 0.3
VISUAL_STORYTELLING_TEMPERATURE = 0.5
PROMPT_QA_TEMPERATURE = 0.15

DEFAULT_ART_STYLE = (
    "Neo-noir graphic novel, inked linework with moody atmospheric cel-shading"
)
DEFAULT_PANEL_COUNT = 5
MAX_RPM = 15

DEFAULT_PROMPT_PROVIDER = os.getenv("COMIC_CREW_PROMPT_PROVIDER", "generic")
LETTERING_IN_IMAGE = os.getenv("COMIC_CREW_LETTERING_IN_IMAGE", "false").lower() in (
    "1",
    "true",
    "yes",
)
MAX_SECONDARY_DETAILS = 3
MAX_DUPLICATE_CLAUSES = 1

_RATE_LIMIT_MARKERS = (
    "429",
    "503",
    "rate limit",
    "rate-limit",
    "too many requests",
    "temporarily unavailable",
    "overloaded",
    "no available",
    "upstream error",
)


class ConfigError(RuntimeError):
    """Raised when required configuration (e.g. the API key) is missing."""


class UpstreamModelError(RuntimeError):
    """Raised when an upstream free model is rate-limited or unavailable."""


def get_api_key() -> str:
    """Return the OpenRouter API key or raise a helpful ConfigError."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise ConfigError(
            "OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your "
            "OpenRouter key, or export OPENROUTER_API_KEY in your shell."
        )
    return api_key


def _provider_model(model_id: str) -> str:
    """Prefix a raw OpenRouter model id with the litellm provider namespace.

    OpenRouter model ids already look like ``google/gemma-4-31b-it:free`` (and the
    router is ``openrouter/free``). litellm needs the ``openrouter/`` provider
    prefix so the request is routed through OpenRouter's OpenAI-compatible API.
    """
    return f"{OPENROUTER_PROVIDER}/{model_id}"


def create_llm(
    model_id: str,
    temperature: float,
    *,
    api_key: Optional[str] = None,
) -> LLM:
    """Build a CrewAI LLM bound to an OpenRouter free-tier model."""
    return LLM(
        model=_provider_model(model_id),
        base_url=OPENROUTER_BASE_URL,
        api_key=api_key or get_api_key(),
        temperature=temperature,
    )


def is_rate_limit_or_unavailable(exc: BaseException) -> bool:
    """Heuristically detect a 429/503-style upstream failure."""
    message = f"{type(exc).__name__}: {exc}".lower()
    return any(marker in message for marker in _RATE_LIMIT_MARKERS)
