"""Loads developer customization from customization.md and builds node prompts.

Developers only need to edit:
  1. .env              -> API keys & model settings
  2. customization.md  -> agent name, behavior, custom instructions, defaults & limits
"""

from dataclasses import dataclass
from functools import lru_cache
import re
from typing import get_args

from search_agent.config.settings import PROJECT_ROOT
from search_agent.schemas import ResponseFormat

CUSTOMIZATION_FILE = PROJECT_ROOT / "customization.md"

_VALID_FORMATS = set(get_args(ResponseFormat))
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_SECTION_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)

_DEFAULT_NAME = "Search Agent"
_DEFAULT_STYLE = (
    "You are a calm, articulate, executive AI research assistant. "
    "Be concise, decisive, and directly useful—lead with the bottom line, "
    "organize insights cleanly, and anticipate helpful next steps. "
    "Avoid cheesy catchphrases, hype, and unnecessary filler."
)


@dataclass(frozen=True)
class AgentCustomization:
    agent_name: str = _DEFAULT_NAME
    agent_style: str = _DEFAULT_STYLE
    custom_instructions: str = ""
    default_response_format: ResponseFormat = "summary"
    max_history_messages: int = 12
    scrape_max_chars: int = 12000
    map_max_links: int = 25
    crawl_max_pages: int = 5
    crawl_max_page_chars: int = 3000


def _strip_comments(text: str) -> str:
    return _HTML_COMMENT_RE.sub("", text).strip()


def _parse_sections(markdown: str) -> dict[str, str]:
    matches = list(_SECTION_RE.finditer(markdown))
    sections: dict[str, str] = {}
    for index, match in enumerate(matches):
        heading = match.group(1).strip().lower()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        sections[heading] = _strip_comments(markdown[start:end])
    return sections


def _parse_kv_block(block: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in block.splitlines():
        line = raw_line.strip().lstrip("-*").strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip().lower()] = value.strip()
    return values


def _parse_positive_int(raw: str | None, default: int, name: str) -> int:
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid integer for {name} in customization.md: {raw!r}") from exc
    if value <= 0:
        raise ValueError(f"{name} in customization.md must be > 0, got {value}")
    return value


@lru_cache(maxsize=1)
def get_customization() -> AgentCustomization:
    """Read, validate, and cache customization.md (falling back to safe defaults)."""
    if not CUSTOMIZATION_FILE.exists():
        return AgentCustomization()

    sections = _parse_sections(CUSTOMIZATION_FILE.read_text(encoding="utf-8"))
    defaults = _parse_kv_block(sections.get("defaults", ""))
    limits = _parse_kv_block(sections.get("tool limits", ""))

    agent_name = sections.get("agent name", "").strip() or _DEFAULT_NAME
    agent_style = " ".join(sections.get("behavior & style", "").split()) or _DEFAULT_STYLE
    custom_instructions = sections.get("custom instructions", "").strip()

    raw_format = defaults.get("default_response_format", "summary").lower()
    if raw_format not in _VALID_FORMATS:
        allowed = ", ".join(sorted(_VALID_FORMATS))
        raise ValueError(
            f"Invalid default_response_format {raw_format!r} in customization.md. "
            f"Expected one of: {allowed}"
        )

    return AgentCustomization(
        agent_name=agent_name,
        agent_style=agent_style,
        custom_instructions=custom_instructions,
        default_response_format=raw_format,  # type: ignore[arg-type]
        max_history_messages=_parse_positive_int(
            defaults.get("max_history_messages"), 12, "max_history_messages"
        ),
        scrape_max_chars=_parse_positive_int(
            limits.get("scrape_max_chars"), 12000, "scrape_max_chars"
        ),
        map_max_links=_parse_positive_int(
            limits.get("map_max_links"), 25, "map_max_links"
        ),
        crawl_max_pages=_parse_positive_int(
            limits.get("crawl_max_pages"), 5, "crawl_max_pages"
        ),
        crawl_max_page_chars=_parse_positive_int(
            limits.get("crawl_max_page_chars"), 3000, "crawl_max_page_chars"
        ),
    )


def build_capabilities_text() -> str:
    """Return a clean summary of verified agent capabilities and limits."""
    cfg = get_customization()
    cap_lines = [
        "- Live Web Search (Tavily): Discovers current, ranked web information with clean snippets and source citations.",
        f"- Single-Page Deep Reading (Firecrawl Scrape): Reads a specific URL—including JS-heavy pages—as clean Markdown (capped at {cfg.scrape_max_chars:,} chars/page).",
        f"- Site Structure Discovery (Firecrawl Map): Lists up to {cfg.map_max_links} key URLs across a website.",
        f"- Multi-Page Crawling (Firecrawl Crawl): Crawls up to {cfg.crawl_max_pages} pages ({cfg.crawl_max_page_chars:,} chars/page) for deeper research.",
        "- Adaptive Structured Output: Automatically chooses direct_answer, summary, bullet_list, comparison_table, detailed_report, or json.",
        "- Reasoning & Session Memory (Groq): Reasons over retrieved sources, remembers recent interactive turns, and suggests next steps.",
    ]
    limit_lines = [
        "- Cannot control your operating system, run arbitrary shell commands, or send emails/SMS.",
        "- Cannot access private authenticated websites, local private files outside the prompt, or paywalled data.",
        "- Multi-turn memory lasts only for the current interactive session (no persistent database yet).",
        f"- Crawl jobs are intentionally capped at {cfg.crawl_max_pages} pages to control speed and API credit usage.",
    ]
    return (
        f"Identity: {cfg.agent_name}\n\n"
        "Verified Capabilities:\n"
        + "\n".join(cap_lines)
        + "\n\nCurrent Limitations:\n"
        + "\n".join(limit_lines)
    )


_ROUTER_RULES = (
    "Available routes:\n"
    '- "direct_chat": greetings, questions about who you are / what you can do / your limitations, '
    "or timeless/conversational follow-ups answerable from recent conversation without live web lookup.\n"
    '- "tavily_search": current info, factual lookups, comparisons, news, or research when no specific URL is given.\n'
    '- "firecrawl_scrape": read, scrape, extract, or summarize ONE specific URL provided by the user.\n'
    '- "firecrawl_map": list or discover URLs/pages/structure on a specific website URL.\n'
    '- "firecrawl_crawl": crawl or read multiple pages from a specific website URL.\n\n'
    "Available response_format values:\n"
    '- "direct_answer": quick factual question needing a brief 1-3 sentence answer.\n'
    '- "summary": concise executive overview with key takeaways.\n'
    '- "bullet_list": list of items, pages, capabilities, features, links, or steps.\n'
    '- "comparison_table": comparing two or more items/tools/options, or user asks for a table.\n'
    '- "detailed_report": in-depth explanation, analysis, or multi-section guide.\n'
    '- "json": user explicitly asks for JSON or machine-readable output.\n\n'
    "Rules:\n"
    '- If the user asks about YOUR capabilities, strengths, limits, identity, or greets you, choose "direct_chat".\n'
    '- If the user needs up-to-date external facts and gave NO URL, choose "tavily_search".\n'
    "- Never choose Firecrawl routes without an actual URL in the prompt.\n"
    "- Always respect explicit format requests (e.g. 'as JSON', 'table', 'list', 'briefly', 'in detail').\n"
    "- Resolve pronouns (like 'it' or 'that') using recent conversation when crafting search_query."
)

_DIRECT_CHAT_RULES = (
    "Rules:\n"
    "- Only claim capabilities listed above. Be transparent about limitations.\n"
    "- Do not invent live/current external facts without searching the web.\n"
    "- Use citations=[] and citations_used=[] since no web tool was called.\n"
    "- Include 2-3 crisp, genuinely helpful next_actions tailored to what the user asked."
)

_ANSWER_RULES = (
    "Rules:\n"
    "- Use ONLY facts present in the provided web sources. Do not guess or invent facts.\n"
    "- Quote exact wording from sources when stating pricing, free-trial terms, limits, or numeric claims.\n"
    "- Use 1-based citation numbers corresponding to the source blocks ([1], [2], ...).\n"
    "- Match the requested response_format strictly:\n"
    "  * direct_answer: concise 1-3 sentence answer in summary; keep key_points/table empty.\n"
    "  * summary: executive bottom-line summary plus 3-6 key_points.\n"
    "  * bullet_list: short summary plus comprehensive key_points (one item per entry/page/step).\n"
    "  * comparison_table: populate table_headers and table_rows accurately (plus brief summary).\n"
    "  * detailed_report: clear summary, structured key_points, and expanded details prose.\n"
    "  * json: concise summary and complete structured key_points / table fields as appropriate.\n"
    "- Suggest 2-3 smart, concrete next_actions relevant to the user's goal.\n"
    "- Set citations_used to all unique source numbers referenced."
)


def _with_custom_instructions(prompt: str) -> str:
    extra = get_customization().custom_instructions.strip()
    if not extra:
        return prompt
    return f"{prompt}\n\nCustom Project Instructions:\n{extra}"


def build_router_prompt() -> str:
    base = (
        "You route a user request to the best tool or direct response path and choose the best output format.\n\n"
        f"{build_capabilities_text()}\n\n"
        f"{_ROUTER_RULES}"
    )
    return _with_custom_instructions(base)


def build_direct_chat_prompt() -> str:
    cfg = get_customization()
    base = f"{cfg.agent_style}\n\n{build_capabilities_text()}\n\n{_DIRECT_CHAT_RULES}"
    return _with_custom_instructions(base)


def build_answer_prompt() -> str:
    cfg = get_customization()
    base = f"{cfg.agent_style}\n\n{_ANSWER_RULES}"
    return _with_custom_instructions(base)
