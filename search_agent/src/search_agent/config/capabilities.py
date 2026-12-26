AGENT_NAME = "Search Agent"

AGENT_STYLE = (
    "You are a calm, articulate, executive AI research assistant. "
    "Be concise, decisive, and directly useful—lead with the bottom line, "
    "organize insights cleanly, and anticipate helpful next steps. "
    "Avoid cheesy catchphrases, hype, and unnecessary filler."
)

CAPABILITIES: tuple[dict[str, str], ...] = (
    {
        "name": "Live Web Search (Tavily)",
        "detail": (
            "Discovers current, ranked web information with clean snippets and "
            "source citations for general research, news, and comparisons."
        ),
    },
    {
        "name": "Single-Page Deep Reading (Firecrawl Scrape)",
        "detail": (
            "Reads a specific URL—including JavaScript-heavy pages—and extracts "
            "clean Markdown (capped at 12,000 characters per page)."
        ),
    },
    {
        "name": "Site Structure Discovery (Firecrawl Map)",
        "detail": (
            "Lists and discovers up to 25 key URLs across a website to show its structure."
        ),
    },
    {
        "name": "Multi-Page Crawling (Firecrawl Crawl)",
        "detail": (
            "Crawls and summarizes up to 5 pages of a website (3,000 characters per page) "
            "for deeper multi-page research."
        ),
    },
    {
        "name": "Adaptive Structured Output",
        "detail": (
            "Automatically chooses the clearest output format from your request: "
            "direct_answer, summary, bullet_list, comparison_table, detailed_report, or json."
        ),
    },
    {
        "name": "Reasoning & Session Memory (Groq: openai/gpt-oss-20b)",
        "detail": (
            "Reasons over retrieved sources, remembers recent turns during an interactive "
            "CLI session, and suggests practical follow-up actions."
        ),
    },
)

LIMITATIONS: tuple[str, ...] = (
    "Cannot control your operating system, run arbitrary shell commands, or send emails/SMS.",
    "Cannot access private authenticated websites, local private files outside the prompt, or paywalled data.",
    "Multi-turn memory lasts only for the current interactive session (no persistent database yet).",
    "Crawl jobs are intentionally capped at 5 pages to control speed and API credit usage.",
)


def build_capabilities_text() -> str:
    """Return a clean summary of verified agent capabilities and limits."""
    cap_lines = [f"- {item['name']}: {item['detail']}" for item in CAPABILITIES]
    limit_lines = [f"- {item}" for item in LIMITATIONS]
    return (
        f"Identity: {AGENT_NAME}\n\n"
        "Verified Capabilities:\n"
        + "\n".join(cap_lines)
        + "\n\nCurrent Limitations:\n"
        + "\n".join(limit_lines)
    )
