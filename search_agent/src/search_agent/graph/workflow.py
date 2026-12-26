from langgraph.graph import END, START, StateGraph

from search_agent.nodes import (
    direct_chat_node,
    firecrawl_crawl_node,
    firecrawl_map_node,
    firecrawl_scrape_node,
    route_request,
    web_search,
    write_answer,
)
from search_agent.state import AgentState, ChatMessage


def _select_tool_node(state: AgentState) -> str:
    return state.get("route") or "tavily_search"


def build_graph():
    """Build and compile the routed LangGraph search workflow."""
    builder = StateGraph(AgentState)

    builder.add_node("route_request", route_request)
    builder.add_node("direct_chat", direct_chat_node)
    builder.add_node("tavily_search", web_search)
    builder.add_node("firecrawl_scrape", firecrawl_scrape_node)
    builder.add_node("firecrawl_map", firecrawl_map_node)
    builder.add_node("firecrawl_crawl", firecrawl_crawl_node)
    builder.add_node("write_answer", write_answer)

    builder.add_edge(START, "route_request")
    builder.add_conditional_edges(
        "route_request",
        _select_tool_node,
        {
            "direct_chat": "direct_chat",
            "tavily_search": "tavily_search",
            "firecrawl_scrape": "firecrawl_scrape",
            "firecrawl_map": "firecrawl_map",
            "firecrawl_crawl": "firecrawl_crawl",
        },
    )

    builder.add_edge("direct_chat", END)
    builder.add_edge("tavily_search", "write_answer")
    builder.add_edge("firecrawl_scrape", "write_answer")
    builder.add_edge("firecrawl_map", "write_answer")
    builder.add_edge("firecrawl_crawl", "write_answer")
    builder.add_edge("write_answer", END)

    return builder.compile()


def run_search_agent(
    question: str,
    chat_history: list[ChatMessage] | None = None,
) -> AgentState:
    """Execute the compiled agent for a single request with optional session context."""
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question must not be empty.")

    graph = build_graph()
    return graph.invoke(
        {
            "question": cleaned_question,
            "chat_history": list(chat_history or []),
        }
    )
