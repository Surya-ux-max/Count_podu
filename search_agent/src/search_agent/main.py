import sys

from search_agent.formatters import format_agent_output
from search_agent.graph import run_search_agent


def _read_question() -> str:
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:]).strip()
    return input("Ask a question: ").strip()


def main() -> None:
    question = _read_question()
    if not question:
        print("Please provide a question.", file=sys.stderr)
        raise SystemExit(1)

    result = run_search_agent(question)
    print("\n" + format_agent_output(result))


if __name__ == "__main__":
    main()
