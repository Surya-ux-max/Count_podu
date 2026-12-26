import sys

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

    print(f"\nSearch Query: {result.get('search_query', question)}\n")
    print("Answer:")
    print(result.get("answer", ""))

    sources = result.get("sources", [])
    if sources:
        print("\nSources:")
        for index, url in enumerate(sources, start=1):
            print(f"[{index}] {url}")


if __name__ == "__main__":
    main()
