from langchain_core.messages import HumanMessage, SystemMessage

from search_agent.llm import extract_message_text, get_chat_model
from search_agent.state import AgentState, SearchResult

_SYSTEM_PROMPT = (
    "You are a clear, accurate research assistant. "
    "Answer the user's question using only the provided web search results. "
    "Cite sources inline using bracketed numbers like [1] or [2]. "
    "If the results do not contain enough information, state that clearly instead of guessing."
)


def _format_results(results: list[SearchResult]) -> str:
    blocks = []
    for index, item in enumerate(results, start=1):
        blocks.append(
            f"[{index}] {item['title']}\nURL: {item['url']}\nSummary: {item['content']}"
        )
    return "\n\n".join(blocks)


def write_answer(state: AgentState) -> dict[str, str]:
    """Synthesize a grounded answer with citations from search results."""
    question = state["question"]
    results = state.get("search_results", [])

    if not results:
        return {"answer": "No web search results were found for this question."}

    context = _format_results(results)
    prompt = f"Question:\n{question}\n\nWeb Search Results:\n{context}"

    model = get_chat_model()
    response = model.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
    )

    answer = extract_message_text(response)
    return {"answer": answer}
