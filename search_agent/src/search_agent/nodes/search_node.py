from search_agent.state import AgentState, SearchResult
from search_agent.tools import search_web


def web_search(state: AgentState) -> dict[str, list[SearchResult] | list[str]]:
    """Run Tavily web search and store normalized results and source URLs."""
    query = state.get("search_query") or state["question"]
    raw_response = search_web(query)

    results: list[SearchResult] = []
    sources: list[str] = []

    for item in raw_response.get("results", []):
        url = (item.get("url") or "").strip()
        title = (item.get("title") or url or "Untitled").strip()
        content = (item.get("content") or "").strip()

        results.append(
            {
                "title": title,
                "url": url,
                "content": content,
            }
        )
        if url and url not in sources:
            sources.append(url)

    return {
        "search_results": results,
        "sources": sources,
    }
