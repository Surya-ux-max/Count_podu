from typing import Any

from search_agent.config import get_customization
from search_agent.state import AgentState, SearchResult
from search_agent.tools import crawl_site, map_site, scrape_url


def _truncate(text: str, limit: int) -> str:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rstrip() + "\n...[truncated]"


def _get_metadata_field(metadata: Any, *keys: str) -> str:
    if metadata is None:
        return ""
    for key in keys:
        value = metadata.get(key) if isinstance(metadata, dict) else getattr(metadata, key, None)
        if value:
            return str(value).strip()
    return ""


def _extract_link_entry(item: Any) -> tuple[str, str, str]:
    if isinstance(item, str):
        return item.strip(), item.strip(), ""
    if isinstance(item, dict):
        url = str(item.get("url") or "").strip()
        title = str(item.get("title") or url or "Link").strip()
        description = str(item.get("description") or "").strip()
        return url, title, description
    url = str(getattr(item, "url", "") or "").strip()
    title = str(getattr(item, "title", "") or url or "Link").strip()
    description = str(getattr(item, "description", "") or "").strip()
    return url, title, description


def firecrawl_scrape_node(state: AgentState) -> dict[str, list[SearchResult] | list[str]]:
    """Scrape a single target URL into clean Markdown via Firecrawl."""
    target_url = state["target_url"]
    scraped = scrape_url(target_url, formats=["markdown"], only_main_content=True)

    markdown = _truncate(scraped.get("markdown") or "", get_customization().scrape_max_chars)
    title = _get_metadata_field(scraped.get("metadata"), "title") or target_url

    results: list[SearchResult] = []
    sources: list[str] = []
    if markdown:
        results.append({"title": title, "url": target_url, "content": markdown})
        sources.append(target_url)

    return {"search_results": results, "sources": sources}


def firecrawl_map_node(state: AgentState) -> dict[str, list[SearchResult] | list[str]]:
    """Discover URLs across a website via Firecrawl map (one result per URL for accurate citations)."""
    target_url = state["target_url"]
    mapped = map_site(target_url, limit=get_customization().map_max_links)
    links = mapped.get("links", [])

    results: list[SearchResult] = []
    sources: list[str] = []

    for item in links:
        url, title, description = _extract_link_entry(item)
        if not url or url in sources:
            continue
        results.append(
            {
                "title": title,
                "url": url,
                "content": description or f"Discovered page at {url}",
            }
        )
        sources.append(url)

    return {"search_results": results, "sources": sources}


def firecrawl_crawl_node(state: AgentState) -> dict[str, list[SearchResult] | list[str]]:
    """Crawl a small bounded set of pages from a target URL via Firecrawl."""
    target_url = state["target_url"]
    cfg = get_customization()
    crawled = crawl_site(target_url, limit=cfg.crawl_max_pages, formats=["markdown"])

    results: list[SearchResult] = []
    sources: list[str] = []

    for doc in crawled.get("data", []):
        metadata = getattr(doc, "metadata", None) if not isinstance(doc, dict) else doc.get("metadata")
        markdown_raw = getattr(doc, "markdown", None) if not isinstance(doc, dict) else doc.get("markdown")
        url = _get_metadata_field(metadata, "source_url", "sourceURL", "url") or target_url
        title = _get_metadata_field(metadata, "title") or url
        content = _truncate(markdown_raw or "", cfg.crawl_max_page_chars)

        if content:
            results.append({"title": title, "url": url, "content": content})
            if url not in sources:
                sources.append(url)

    return {"search_results": results, "sources": sources}
