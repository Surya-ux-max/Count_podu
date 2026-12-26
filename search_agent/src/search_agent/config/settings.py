import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)

_VALID_SEARCH_DEPTHS = {"basic", "advanced", "fast", "ultra-fast"}
_DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


@dataclass(frozen=True)
class Settings:
    tavily_api_key: str
    tavily_search_depth: str = "basic"
    tavily_max_results: int = 5
    groq_api_key: str = ""
    groq_model: str = _DEFAULT_GROQ_MODEL
    groq_temperature: float = 0.2
    firecrawl_api_key: str = ""


def _clean_secret(raw_value: str | None) -> str:
    value = (raw_value or "").strip()
    lower = value.lower()
    # Treat untouched .env.example placeholders as unset so users get a clear setup error.
    if not value or (lower.startswith("your-") and lower.endswith("-here")):
        return ""
    return value


def _parse_positive_int(raw_value: str | None, default: int, name: str) -> int:
    if raw_value is None or raw_value.strip() == "":
        return default
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"Invalid integer for {name}: {raw_value!r}") from exc
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0, got {value}")
    return value


def _parse_temperature(raw_value: str | None, default: float) -> float:
    if raw_value is None or raw_value.strip() == "":
        return default
    try:
        value = float(raw_value)
    except ValueError as exc:
        raise ValueError(f"Invalid float for GROQ_TEMPERATURE: {raw_value!r}") from exc
    if not (0.0 <= value <= 2.0):
        raise ValueError(f"GROQ_TEMPERATURE must be between 0.0 and 2.0, got {value}")
    return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    search_depth = (os.getenv("TAVILY_SEARCH_DEPTH") or "basic").strip().lower()
    if search_depth not in _VALID_SEARCH_DEPTHS:
        allowed = ", ".join(sorted(_VALID_SEARCH_DEPTHS))
        raise ValueError(
            f"Invalid TAVILY_SEARCH_DEPTH {search_depth!r}. Expected one of: {allowed}"
        )

    groq_model = (os.getenv("GROQ_MODEL") or _DEFAULT_GROQ_MODEL).strip()

    return Settings(
        tavily_api_key=_clean_secret(os.getenv("TAVILY_API_KEY")),
        tavily_search_depth=search_depth,
        tavily_max_results=_parse_positive_int(
            os.getenv("TAVILY_MAX_RESULTS"),
            default=5,
            name="TAVILY_MAX_RESULTS",
        ),
        groq_api_key=_clean_secret(os.getenv("GROQ_API_KEY")),
        groq_model=groq_model,
        groq_temperature=_parse_temperature(os.getenv("GROQ_TEMPERATURE"), default=0.2),
        # Prefer standard uppercase FIRECRAWL_API_KEY; fall back to lowercase for local .env compatibility.
        firecrawl_api_key=_clean_secret(
            os.getenv("FIRECRAWL_API_KEY") or os.getenv("firecrawl_api_key")
        ),
    )
