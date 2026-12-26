from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.llm import extract_message_text, get_chat_model
from search_agent.state import AgentState

_SYSTEM_PROMPT = (
    "You convert a user's question into one concise, effective web search query. "
    "Return only the query text with no quotes, explanations, or extra lines."
)


def plan_query(state: AgentState) -> dict[str, str]:
    """Refine the user's question into a focused web search query."""
    question = state["question"].strip()
    if not question:
        raise ValueError("Question must not be empty.")

    model = get_chat_model()
    response = model.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=question),
        ]
    )

    candidate = extract_message_text(response).strip().strip('"').strip("'")
    # Fall back to the original question if the model returns an empty query.
    search_query = candidate.splitlines()[0].strip() if candidate else question

    return {"search_query": search_query}
