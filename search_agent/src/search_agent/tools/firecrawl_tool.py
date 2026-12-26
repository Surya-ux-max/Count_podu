from typing import Any

from firecrawl import Firecrawl

from search_agent.config import get_settings


def get_firecrawl_client(api_key: str | None = None) -> Firecrawl:
    """Create a Firecrawl client using an explicit key or FIRECRAWL_API_KEY from env."""
    resolved_key = (api_key or get_settings().firecrawl_api_key).strip()
    if not resolved_key:
        raise ValueError(
            "FIRECRAWL_API_KEY is not set. Copy .env.example to .env and add your Firecrawl key."
        )
    return Firecrawl(api_key=resolved_key)


def scrape_url(
    url: str,
    *,
    formats: list[str] | None = None,
    only_main_content: bool = True,
) -> dict[str, Any]:
    """Scrape a single URL into clean Markdown, HTML, or structured formats."""
    cleaned_url = url.strip()
    if not cleaned_url:
        raise ValueError("URL must not be empty.")

    client = get_firecrawl_client()
    doc = client.scrape(
        cleaned_url,
        formats=formats or ["markdown"],
        only_main_content=only_main_content,
    )
    return {
        "url": cleaned_url,
        "markdown": getattr(doc, "markdown", None),
        "html": getattr(doc, "html", None),
        "metadata": getattr(doc, "metadata", None),
    }


def map_site(
    url: str,
    *,
    limit: int = 25,
    search: str | None = None,
) -> dict[str, Any]:
    """Discover URLs across a website quickly using Firecrawl map."""
    cleaned_url = url.strip()
    if not cleaned_url:
        raise ValueError("URL must not be empty.")

    client = get_firecrawl_client()
    result = client.map(cleaned_url, limit=limit, search=search)
    links = getattr(result, "links", []) or []
    return {
        "url": cleaned_url,
        "links": links,
    }


def crawl_site(
    url: str,
    *,
    limit: int = 10,
    formats: list[str] | None = None,
) -> dict[str, Any]:
    """Crawl multiple pages of a website and return scraped page documents."""
    cleaned_url = url.strip()
    if not cleaned_url:
        raise ValueError("URL must not be empty.")

    client = get_firecrawl_client()
    job = client.crawl(
        cleaned_url,
        limit=limit,
        formats=formats or ["markdown"],
    )
    return {
        "url": cleaned_url,
        "status": getattr(job, "status", None),
        "data": getattr(job, "data", []) or [],
    }


def search_firecrawl(query: str, *, limit: int = 5) -> dict[str, Any]:
    """Run a live web search via Firecrawl."""
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Search query must not be empty.")

    client = get_firecrawl_client()
    result = client.search(cleaned_query, limit=limit)
    return {
        "query": cleaned_query,
        "web": getattr(result, "web", []) or [],
    }
