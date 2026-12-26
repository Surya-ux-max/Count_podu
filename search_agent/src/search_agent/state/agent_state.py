from typing import Any, TypedDict

from search_agent.schemas import ResponseFormat, RouteName


class SearchResult(TypedDict):
    title: str
    url: str
    content: str


class ChatMessage(TypedDict):
    role: str
    content: str


class AgentState(TypedDict, total=False):
    """Shared state passed between LangGraph nodes."""

    question: str
    chat_history: list[ChatMessage]
    route: RouteName
    route_reason: str
    response_format: ResponseFormat
    target_url: str
    search_query: str
    search_results: list[SearchResult]
    structured_response: dict[str, Any]
    answer: str
    sources: list[str]
