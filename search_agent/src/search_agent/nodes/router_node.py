import re

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.llm import get_chat_model
from search_agent.schemas import RouteDecision
from search_agent.state import AgentState

_URL_PATTERN = re.compile(r"https?://[^\s<>\"')]+", re.IGNORECASE)

_SYSTEM_PROMPT = (
    "You route a user request to the best web tool and pick the best output format.\n"
    "\n"
    "Available routes:\n"
    '- "tavily_search": general questions, current info, comparisons, or when no specific URL is given.\n'
    '- "firecrawl_scrape": read, scrape, extract, or summarize ONE specific URL provided by the user.\n'
    '- "firecrawl_map": list or discover URLs/pages/structure on a specific website URL.\n'
    '- "firecrawl_crawl": crawl or read multiple pages from a specific website URL.\n'
    "\n"
    "Available response_format values:\n"
    '- "direct_answer": quick factual question needing a brief 1-3 sentence answer.\n'
    '- "summary": concise overview with key takeaways.\n'
    '- "bullet_list": list of items, pages, features, links, or steps.\n'
    '- "comparison_table": comparing two or more items/tools/options, or user asks for a table.\n'
    '- "detailed_report": in-depth explanation, analysis, or multi-section guide.\n'
    '- "json": user explicitly asks for JSON or machine-readable output.\n'
    "\n"
    "Rules:\n"
    '- If the user provides NO URL, always choose route "tavily_search".\n'
    '- If the user explicitly asks for Tavily, choose "tavily_search".\n'
    "- If the user provides a URL and asks for Firecrawl or full-page reading, pick the matching Firecrawl route.\n"
    "- Always respect explicit format requests (e.g. 'as JSON', 'table', 'list', 'briefly', 'in detail').\n"
    "- For tavily_search, make search_query one concise effective web query."
)


def _extract_first_url(text: str) -> str:
    match = _URL_PATTERN.search(text)
    if not match:
        return ""
    return match.group(0).rstrip(".,;:!?")


def route_request(state: AgentState) -> dict[str, str]:
    """Choose both the web tool route and the output format from user input."""
    question = state["question"].strip()
    if not question:
        raise ValueError("Question must not be empty.")

    target_url = _extract_first_url(question)

    router_llm = get_chat_model().with_structured_output(
        RouteDecision, method="json_schema"
    )
    decision: RouteDecision = router_llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=question),
        ]
    )

    route = decision.route
    # Safety guard: Firecrawl page/site tools require a real URL from the prompt.
    if route != "tavily_search" and not target_url:
        route = "tavily_search"

    search_query = decision.search_query.strip() or question

    return {
        "route": route,
        "route_reason": decision.reason.strip(),
        "response_format": decision.response_format,
        "target_url": target_url,
        "search_query": search_query,
    }
