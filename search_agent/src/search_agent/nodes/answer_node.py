from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.formatters import format_agent_output
from search_agent.llm import get_chat_model
from search_agent.schemas import AgentResponse
from search_agent.state import AgentState, SearchResult

_SYSTEM_PROMPT = (
    "You are an accurate research assistant that returns structured output matching the requested format.\n"
    "Rules:\n"
    "- Use ONLY facts present in the provided web sources. Do not guess or invent facts.\n"
    "- Quote exact wording from sources when stating pricing, free-trial terms, limits, or numeric claims.\n"
    "- Use 1-based citation numbers corresponding to the source blocks ([1], [2], ...).\n"
    "- Match the requested response_format strictly:\n"
    "  * direct_answer: put the concise 1-3 sentence answer in summary; keep key_points/table empty.\n"
    "  * summary: concise summary plus 3-6 key_points.\n"
    "  * bullet_list: short summary plus comprehensive key_points (one item per entry/page/step).\n"
    "  * comparison_table: populate table_headers and table_rows accurately (plus brief summary).\n"
    "  * detailed_report: clear summary, structured key_points, and expanded details prose.\n"
    "  * json: concise summary and complete structured key_points / table fields as appropriate.\n"
    "- Set citations_used to all unique source numbers referenced."
)


def _format_results(results: list[SearchResult]) -> str:
    blocks = []
    for index, item in enumerate(results, start=1):
        blocks.append(
            f"[{index}] {item['title']}\nURL: {item['url']}\nSummary: {item['content']}"
        )
    return "\n\n".join(blocks)


def write_answer(state: AgentState) -> dict[str, Any]:
    """Synthesize a schema-validated, grounded response adapted to the user's request."""
    question = state["question"]
    response_format = state.get("response_format", "summary")
    results = state.get("search_results", [])

    if not results:
        empty_response = AgentResponse(
            format=response_format,
            title="No Results Found",
            summary="No web results were found for this request.",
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

    # Keep format synchronized with the router's selected format.
    response.format = response_format
    structured = response.model_dump()
    merged_state = {**state, "structured_response": structured}

    return {
        "structured_response": structured,
        "answer": format_agent_output(merged_state),
    }
