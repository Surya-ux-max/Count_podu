import re

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.config import build_router_prompt
from search_agent.llm import get_chat_model
from search_agent.schemas import RouteDecision
from search_agent.state import AgentState, ChatMessage

_URL_PATTERN = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)


def _extract_first_url(text: str) -> str:
    match = _URL_PATTERN.search(text)
    if not match:
        return ""
    return match.group(0).rstrip(".,;:!?")


def _format_history(history: list[ChatMessage]) -> str:
    if not history:
        return "None"
    return "\n".join(f"{msg['role'].capitalize()}: {msg['content']}" for msg in history[-6:])


def route_request(state: AgentState) -> dict[str, str]:
    """Choose the execution route and output format based on intent and conversation context."""
    question = state["question"].strip()
    if not question:
        raise ValueError("Question must not be empty.")

    target_url = _extract_first_url(question)
    history = state.get("chat_history", [])

    router_input = (
        f"Recent Conversation:\n{_format_history(history)}\n\n"
        f"Current Request:\n{question}"
    )

    router_llm = get_chat_model().with_structured_output(
        RouteDecision, method="json_schema"
    )
    decision: RouteDecision = router_llm.invoke(
        [
            SystemMessage(content=build_router_prompt()),
            HumanMessage(content=router_input),
        ]
    )

    route = decision.route
    # Safety guard: Firecrawl page/site tools require a real URL from the prompt.
    if route in {"firecrawl_scrape", "firecrawl_map", "firecrawl_crawl"} and not target_url:
        route = "tavily_search"

    search_query = decision.search_query.strip() or question

    return {
        "route": route,
        "route_reason": decision.reason.strip(),
        "response_format": decision.response_format,
        "target_url": target_url,
        "search_query": search_query,
    }
