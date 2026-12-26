from functools import lru_cache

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
