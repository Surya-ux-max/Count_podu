from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.config.capabilities import AGENT_STYLE
from search_agent.formatters import format_agent_output
from search_agent.llm import get_chat_model
from search_agent.schemas import AgentResponse
from search_agent.state import AgentState, ChatMessage, SearchResult

_SYSTEM_PROMPT = (
    f"{AGENT_STYLE}\n\n"
    "Rules:\n"
    "- Use ONLY facts present in the provided web sources. Do not guess or invent facts.\n"
    "- Quote exact wording from sources when stating pricing, free-trial terms, limits, or numeric claims.\n"
    "- Use 1-based citation numbers corresponding to the source blocks ([1], [2], ...).\n"
    "- Match the requested response_format strictly:\n"
    "  * direct_answer: concise 1-3 sentence answer in summary; keep key_points/table empty.\n"
    "  * summary: executive bottom-line summary plus 3-6 key_points.\n"
    "  * bullet_list: short summary plus comprehensive key_points (one item per entry/page/step).\n"
    "  * comparison_table: populate table_headers and table_rows accurately (plus brief summary).\n"
    "  * detailed_report: clear summary, structured key_points, and expanded details prose.\n"
    "  * json: concise summary and complete structured key_points / table fields as appropriate.\n"
    "- Suggest 2-3 smart, concrete next_actions relevant to the user's goal.\n"
    "- Set citations_used to all unique source numbers referenced."
)


def _format_results(results: list[SearchResult]) -> str:
    blocks = []
    for index, item in enumerate(results, start=1):
        blocks.append(
            f"[{index}] {item['title']}\nURL: {item['url']}\nSummary: {item['content']}"
        )
    return "\n\n".join(blocks)


def _format_history(history: list[ChatMessage]) -> str:
    if not history:
        return "None"
    return "\n".join(f"{msg['role'].capitalize()}: {msg['content']}" for msg in history[-6:])


def write_answer(state: AgentState) -> dict[str, Any]:
    """Synthesize a schema-validated, grounded executive response."""
    question = state["question"]
    response_format = state.get("response_format", "summary")
    results = state.get("search_results", [])
    history = state.get("chat_history", [])

    if not results:
        empty_response = AgentResponse(
            format=response_format,
            title="No Results Found",
            summary="I couldn't retrieve any web results for that request.",
            next_actions=[
                "Rephrase the question with more specific keywords.",
                "Provide a direct URL if you want me to read a specific page with Firecrawl.",
            ],
        )
        structured = empty_response.model_dump()
        merged_state: AgentState = {**state, "structured_response": structured}
        return {
            "structured_response": structured,
            "answer": format_agent_output(merged_state),
        }

    context = _format_results(results)
    prompt = (
        f"Requested response_format: {response_format}\n\n"
        f"Recent Conversation:\n{_format_history(history)}\n\n"
        f"User Request:\n{question}\n\n"
        f"Web Sources:\n{context}"
    )

    structured_llm = get_chat_model().with_structured_output(
        AgentResponse, method="json_schema"
    )
    response: AgentResponse = structured_llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
    )

    response.format = response_format
    structured = response.model_dump()
    merged_state = {**state, "structured_response": structured}

    return {
        "structured_response": structured,
        "answer": format_agent_output(merged_state),
    }
