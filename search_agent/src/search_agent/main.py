import platform
import sys

from search_agent.config import CUSTOMIZATION_FILE, ENV_FILE, get_customization, get_settings
from search_agent.formatters import format_agent_output
from search_agent.graph import run_search_agent
from search_agent.state import ChatMessage

_USAGE = (
    "Usage:\n"
    "  search-agent                 Start an interactive multi-turn session\n"
    '  search-agent "<prompt>"      Run a single request and exit\n'
    "  search-agent --check         Verify local environment and API key setup\n"
    "  search-agent --help          Show this help message"
)


def _run_check() -> int:
    """Validate local setup without printing any secret values."""
    print(f"Python: {platform.python_version()}")
    print(f".env file: {'found' if ENV_FILE.exists() else 'missing (copy .env.example to .env)'}")
    print(f"customization.md: {'found' if CUSTOMIZATION_FILE.exists() else 'missing (using built-in defaults)'}")

    try:
        settings = get_settings()
        customization = get_customization()
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        return 1

    print(f"Agent name: {customization.agent_name} (default_format={customization.default_response_format})")
    print(f"Groq model: {settings.groq_model} (temperature={settings.groq_temperature})")
    print(f"GROQ_API_KEY:      {'OK' if settings.groq_api_key else 'MISSING (required)'}")
    print(f"TAVILY_API_KEY:    {'OK' if settings.tavily_api_key else 'MISSING (needed for web search)'}")
    print(f"FIRECRAWL_API_KEY: {'OK' if settings.firecrawl_api_key else 'MISSING (needed for scrape/map/crawl)'}")

    if not settings.groq_api_key:
        print("\nSetup incomplete: add GROQ_API_KEY to .env before running the agent.")
        return 1

    print("\nReady to run.")
    return 0


def _summarize_turn(result: dict) -> str:
    structured = result.get("structured_response") or {}
    summary = (structured.get("summary") or "").strip()
    title = (structured.get("title") or "").strip()
    if title and summary:
        return f"{title}: {summary}"
    return summary or title or ""


def _run_interactive() -> None:
    cfg = get_customization()
    history: list[ChatMessage] = []
    print(f"{cfg.agent_name} online. Ask anything (type 'exit' or 'quit' to close).")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{cfg.agent_name} standing by.")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            print(f"{cfg.agent_name} standing by.")
            break

        result = run_search_agent(question, chat_history=history)
        print("\n" + format_agent_output(result))

        history.append({"role": "user", "content": question})
        assistant_summary = _summarize_turn(result)
        if assistant_summary:
            history.append({"role": "assistant", "content": assistant_summary})
        history = history[-cfg.max_history_messages:]


def main() -> None:
    args = sys.argv[1:]

    if args and args[0] in {"-h", "--help"}:
        print(_USAGE)
        return

    if args and args[0] == "--check":
        raise SystemExit(_run_check())

    if args:
        question = " ".join(args).strip()
        if not question:
            print("Please provide a question.", file=sys.stderr)
            raise SystemExit(1)
        result = run_search_agent(question)
        print("\n" + format_agent_output(result))
        return

    _run_interactive()


if __name__ == "__main__":
    main()
