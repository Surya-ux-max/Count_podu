from functools import lru_cache
from typing import Any

from langchain_groq import ChatGroq

from search_agent.config import get_settings


@lru_cache(maxsize=1)
def get_chat_model() -> ChatGroq:
    """Create and cache the Groq chat model configured in .env."""
    settings = get_settings()
    if not settings.groq_api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your Groq key."
        )

    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=settings.groq_temperature,
        timeout=30,
        max_retries=2,
    )


def extract_message_text(message: Any) -> str:
    """Safely extract plain text from a LangChain model response."""
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = [
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        ]
        return "\n".join(part.strip() for part in parts if part and part.strip())
    return str(content).strip()
