from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.config.capabilities import AGENT_STYLE, build_capabilities_text
from search_agent.formatters import format_agent_output
from search_agent.llm import get_chat_model
from search_agent.schemas import AgentResponse
from search_agent.state import AgentState, ChatMessage


def _format_history(history: list[ChatMessage]) -> str:
    if not history:
        return "None"
    lines = [f"{msg['role'].capitalize()}: {msg['content']}" for msg in history[-6:]]
    return "\n".join(lines)


def direct_chat_node(state: AgentState) -> dict[str, Any]:
    """Answer greetings, capability questions, or follow-ups without calling web tools."""
    question = state["question"]
    response_format = state.get("response_format", "summary")
    history = state.get("chat_history", [])

    system_prompt = (
        f"{AGENT_STYLE}\n\n"
        f"{build_capabilities_text()}\n\n"
        "Rules:\n"
        "- Only claim capabilities listed above. Be transparent about limitations.\n"
        "- Do not invent live/current external facts without searching the web.\n"
        "- Use citations=[] and citations_used=[] since no web tool was called.\n"
        "- Include 2-3 crisp, genuinely helpful next_actions tailored to what the user asked."
    )

    user_prompt = (
        f"Requested response_format: {response_format}\n\n"
        f"Recent Conversation:\n{_format_history(history)}\n\n"
        f"User Request:\n{question}"
    )

    structured_llm = get_chat_model().with_structured_output(
        AgentResponse, method="json_schema"
    )
    response: AgentResponse = structured_llm.invoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
    )

    response.format = response_format
    response.citations_used = []
    structured = response.model_dump()
    merged_state: AgentState = {**state, "sources": [], "structured_response": structured}

    return {
        "sources": [],
        "structured_response": structured,
        "answer": format_agent_output(merged_state),
    }
