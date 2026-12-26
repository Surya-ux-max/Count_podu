import sys

from search_agent.config.capabilities import AGENT_NAME
from search_agent.formatters import format_agent_output
from search_agent.graph import run_search_agent
from search_agent.state import ChatMessage

_MAX_HISTORY_MESSAGES = 12


def _summarize_turn(result: dict) -> str:
    structured = result.get("structured_response") or {}
    summary = (structured.get("summary") or "").strip()
    title = (structured.get("title") or "").strip()
    if title and summary:
        return f"{title}: {summary}"
    return summary or title or ""


def _run_interactive() -> None:
    history: list[ChatMessage] = []
    print(f"{AGENT_NAME} online. Ask anything (type 'exit' or 'quit' to close).")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{AGENT_NAME} standing by.")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            print(f"{AGENT_NAME} standing by.")
            break

        result = run_search_agent(question, chat_history=history)
        print("\n" + format_agent_output(result))

        history.append({"role": "user", "content": question})
        assistant_summary = _summarize_turn(result)
        if assistant_summary:
            history.append({"role": "assistant", "content": assistant_summary})
        history = history[-_MAX_HISTORY_MESSAGES:]


def main() -> None:
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:]).strip()
        if not question:
            print("Please provide a question.", file=sys.stderr)
            raise SystemExit(1)
        result = run_search_agent(question)
        print("\n" + format_agent_output(result))
        return

    _run_interactive()


if __name__ == "__main__":
    main()
