from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.config import build_answer_prompt, get_customization
from search_agent.formatters import format_agent_output
from search_agent.llm import get_chat_model
from search_agent.schemas import AgentResponse
from search_agent.state import AgentState, ChatMessage, SearchResult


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
    response_format = state.get("response_format", get_customization().default_response_format)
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
            SystemMessage(content=build_answer_prompt()),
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
