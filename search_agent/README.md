# Search Agent

A clean, modular web search agent built with **LangGraph**, **Tavily**, **Firecrawl**, and **Groq (`openai/gpt-oss-20b`)**.

> **Cloned this repo?** Start with [message_to_developers.md](message_to_developers.md) — you only need to edit **`.env`** and **[customization.md](customization.md)** (no Python edits required!).  
> For a full beginner-friendly walkthrough of every file, read [docs.md](docs.md).

## Workflow

```text
                         ┌──► direct_chat      ──► END (direct reply, no web call)
                         ├──► tavily_search    ──┐
START ──► route_request ─┼──► firecrawl_scrape ──┼──► write_answer (Groq) ──► END
                         ├──► firecrawl_map    ──┤
                         └──► firecrawl_crawl  ──┘
```

- Greetings / capability questions / follow-ups → **Direct Chat** (`direct_chat`, zero web credits used)
- General questions & comparisons → **Tavily** (`tavily_search`)
- Single URL to read/scrape/summarize → **Firecrawl** (`firecrawl_scrape`)
- Website URL discovery/mapping → **Firecrawl** (`firecrawl_map`)
- Multi-page site crawl (capped at 5 pages) → **Firecrawl** (`firecrawl_crawl`)

### Adaptive Structured Output Formats
The router also picks the output format automatically from your prompt (validated with Pydantic `json_schema`):
- `direct_answer`, `summary`, `bullet_list`, `comparison_table`, `detailed_report`, or `json`

## Prerequisites

- **Python 3.14+**
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)** *(recommended; `pip` fallback included below)*
- API keys:
  - **Groq** (`GROQ_API_KEY`, required) — https://console.groq.com
  - **Tavily** (`TAVILY_API_KEY`, for web search) — https://app.tavily.com
  - **Firecrawl** (`FIRECRAWL_API_KEY`, for scrape/map/crawl) — https://www.firecrawl.dev

## Quick Start (Clone from GitHub)

### 1. Clone and enter the project folder

```bash
git clone https://github.com/Surya-ux-max/Count_podu.git
cd Count_podu/search_agent
```

### 2. Install dependencies

Using `uv` (recommended):
```bash
uv sync
```

<details>
<summary>Alternative: using standard <code>pip</code> + <code>venv</code></summary>

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -e .
```
</details>

### 3. Configure your API keys & customization

Only **two root files** need your edits:
1. **`.env`** — copy `.env.example` to `.env` and fill in your API keys (`.env` is gitignored and never committed).
2. **[customization.md](customization.md)** — plain-English agent name, style, custom instructions, default format, memory length, and tool limits.

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bash
# macOS / Linux
cp .env.example .env
```

### 4. Verify your setup

```bash
uv run search-agent --check
```

This confirms Python, `.env`, and which API keys are configured (without ever printing any secret values).

### 5. Run the agent

```bash
# Interactive multi-turn session (keeps last 6 turns in memory)
uv run search-agent

# One-shot prompts
uv run search-agent "What can you do, and what are your limits?"
uv run search-agent "Compare Tavily vs Firecrawl for AI agents"
uv run search-agent "Return as JSON the main features of https://www.firecrawl.dev/"
uv run search-agent "Map the main pages on https://www.firecrawl.dev/"
uv run search-agent "Crawl https://www.firecrawl.dev/ and summarize the main features"
```

*(If you used `pip` instead of `uv`, run `search-agent --check` and `search-agent` with your `.venv` activated.)*

## Project Structure

```text
search_agent/
├── src/
│   └── search_agent/
│       ├── config/
│       │   ├── settings.py      # Environment loading & validated config
│       │   └── customize.py     # Loads & validates customization.md; builds prompts
│       ├── llm/
│       │   └── client.py        # Groq ChatGroq factory
│       ├── schemas/
│       │   └── responses.py     # Pydantic schemas (RouteDecision, AgentResponse)
│       ├── state/
│       │   └── agent_state.py   # Shared LangGraph state definitions
│       ├── tools/
│       │   ├── tavily_tool.py     # Official Tavily Python SDK wrapper
│       │   └── firecrawl_tool.py  # Official Firecrawl SDK wrapper (scrape/map/crawl/search)
│       ├── nodes/
│       │   ├── router_node.py     # Picks tool/direct route & output format
│       │   ├── chat_node.py       # Handles greetings, capabilities & follow-ups
│       │   ├── search_node.py     # Executes Tavily search & collects sources
│       │   ├── firecrawl_node.py  # Firecrawl scrape/map/crawl nodes (bounded)
│       │   └── answer_node.py     # Returns schema-validated grounded response
│       ├── formatters/
│       │   └── response_formatter.py  # Adaptive Markdown/table/JSON renderer
│       ├── graph/
│       │   └── workflow.py      # Compiles & runs the LangGraph pipeline
│       └── main.py              # CLI entrypoint (--check, --help, interactive, one-shot)
├── .env.example                 # Safe environment variable template
├── .gitattributes               # Cross-platform line endings
├── .gitignore
├── .python-version
├── customization.md             # Plain-English agent customization (no Python edits!)
├── docs.md                      # Step-by-step beginner guide
├── message_to_developers.md     # Quick onboarding & customization guide
├── pyproject.toml
└── uv.lock
```

## Notes

- Untouched `.env.example` placeholder values (`your-...-here`) are treated as missing so you get clear setup instructions instead of `401` errors.
- Crawl jobs are bounded to **5 pages** (`3,000` chars/page), single scrapes to **12,000 chars**, and maps to **25 URLs** to keep responses fast and protect API credits.
