import re

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.config.capabilities import build_capabilities_text
from search_agent.llm import get_chat_model
from search_agent.schemas import RouteDecision
from search_agent.state import AgentState, ChatMessage

_URL_PATTERN = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)

_SYSTEM_PROMPT = (
    "You route a user request to the best tool or direct response path and choose the best output format.\n\n"
    f"{build_capabilities_text()}\n\n"
    "Available routes:\n"
    '- "direct_chat": greetings, questions about who you are / what you can do / your limitations, '
    "or timeless/conversational follow-ups answerable from recent conversation without live web lookup.\n"
    '- "tavily_search": current info, factual lookups, comparisons, news, or research when no specific URL is given.\n'
    '- "firecrawl_scrape": read, scrape, extract, or summarize ONE specific URL provided by the user.\n'
    '- "firecrawl_map": list or discover URLs/pages/structure on a specific website URL.\n'
    '- "firecrawl_crawl": crawl or read multiple pages from a specific website URL.\n\n'
    "Available response_format values:\n"
    '- "direct_answer": quick factual question needing a brief 1-3 sentence answer.\n'
    '- "summary": concise executive overview with key takeaways.\n'
    '- "bullet_list": list of items, pages, capabilities, features, links, or steps.\n'
    '- "comparison_table": comparing two or more items/tools/options, or user asks for a table.\n'
    '- "detailed_report": in-depth explanation, analysis, or multi-section guide.\n'
    '- "json": user explicitly asks for JSON or machine-readable output.\n\n'
    "Rules:\n"
    "- If the user asks about YOUR capabilities, strengths, limits, identity, or greets you, choose \"direct_chat\".\n"
    "- If the user needs up-to-date external facts and gave NO URL, choose \"tavily_search\".\n"
    "- Never choose Firecrawl routes without an actual URL in the prompt.\n"
    "- Always respect explicit format requests (e.g. 'as JSON', 'table', 'list', 'briefly', 'in detail').\n"
    "- Resolve pronouns (like 'it' or 'that') using recent conversation when crafting search_query."
)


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
            SystemMessage(content=_SYSTEM_PROMPT),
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
