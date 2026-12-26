from langgraph.graph import END, START, StateGraph

from search_agent.nodes import plan_query, web_search, write_answer
from search_agent.state import AgentState


def build_graph():
    """Build and compile the 3-step LangGraph search workflow."""
    builder = StateGraph(AgentState)

    builder.add_node("plan_query", plan_query)
    builder.add_node("web_search", web_search)
    builder.add_node("write_answer", write_answer)

    builder.add_edge(START, "plan_query")
    builder.add_edge("plan_query", "web_search")
    builder.add_edge("web_search", "write_answer")
    builder.add_edge("write_answer", END)

    return builder.compile()


def run_search_agent(question: str) -> AgentState:
    """Execute the compiled search agent for a single user question."""
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question must not be empty.")

    graph = build_graph()
    return graph.invoke({"question": cleaned_question})
