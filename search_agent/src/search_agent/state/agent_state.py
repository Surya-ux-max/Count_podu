from typing import TypedDict


class SearchResult(TypedDict):
    title: str
    url: str
    content: str


class AgentState(TypedDict, total=False):
    """Shared state passed between LangGraph nodes."""

    question: str
    search_query: str
    search_results: list[SearchResult]
    answer: str
    sources: list[str]
