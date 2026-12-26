from typing import Any

from tavily import TavilyClient

from search_agent.config import get_settings


def get_tavily_client(api_key: str | None = None) -> TavilyClient:
    """Create a TavilyClient using an explicit key or TAVILY_API_KEY from env."""
    resolved_key = (api_key or get_settings().tavily_api_key).strip()
    if not resolved_key:
        raise ValueError(
            "TAVILY_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return TavilyClient(api_key=resolved_key)


def search_web(
    query: str,
    *,
    max_results: int | None = None,
    search_depth: str | None = None,
    include_answer: bool = False,
) -> dict[str, Any]:
    """Run a live web search through the official Tavily Python SDK."""
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Search query must not be empty.")

    settings = get_settings()
    client = get_tavily_client()

    return client.search(
        query=cleaned_query,
        max_results=max_results if max_results is not None else settings.tavily_max_results,
        search_depth=search_depth or settings.tavily_search_depth,
        include_answer=include_answer,
    )


def extract_urls(urls: list[str]) -> dict[str, Any]:
    """Extract clean content from one or more URLs via Tavily."""
    cleaned_urls = [url.strip() for url in urls if url and url.strip()]
    if not cleaned_urls:
        raise ValueError("At least one valid URL is required.")

    client = get_tavily_client()
    return client.extract(urls=cleaned_urls)
