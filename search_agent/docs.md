# Search Agent — Step-by-Step Beginner Guide

This guide walks you through **every step** we took to build this **LangGraph + Tavily + Firecrawl + Groq (`openai/gpt-oss-20b`)** search agent from scratch—so you can read, understand, and rebuild the exact same project on your own computer.

---

## How the Agent Works

When you ask a question, the agent runs a **routed LangGraph workflow** that decides whether to reply directly or call **Tavily** / **Firecrawl**:

```text
Your Prompt
     │
     ▼
1. route_request (Groq: openai/gpt-oss-20b)
   Knows its verified capabilities & recent chat history, then picks route + format:
   - Greetings / capabilities / limits → direct_chat (no web call)
   - No URL / general question         → tavily_search
   - Single URL to read/scrape         → firecrawl_scrape
   - URL to discover/list pages        → firecrawl_map
   - URL to crawl multiple pages       → firecrawl_crawl (capped at 5 pages)
     │
     ├──► direct_chat      (direct reply + customize.py) ──► END
     ├──► tavily_search    (Tavily Python SDK)                ──┐
     ├──► firecrawl_scrape (Firecrawl SDK → clean Markdown)   ──┤
     ├──► firecrawl_map    (Firecrawl SDK → per-URL results)  ──┤
     └──► firecrawl_crawl  (Firecrawl SDK → multi-page MD)    ──┘
                                                                │
                                                                ▼
                                                2. write_answer (Groq)
                                                   Executive summary, citations [1],
                                                   adaptive format & next_actions
                                                                │
                                                                ▼
                                                               END
```

Why this design?
- Every tool outputs the **same normalized shape** (`search_results` + `sources`), so `write_answer` works for both Tavily and Firecrawl with zero duplicate code.
- Each file has **one clear job** (easy to read, debug, and extend).
- Swapping Groq, Tavily, or Firecrawl later only touches one file.

---

## Step 1 — Prerequisites

Install these on your machine first:
1. **Python 3.14+** — check with `python --version`
2. **uv** (fast Python package & environment manager) — check with `uv --version`
3. **Node.js 20.1+** *(optional, only needed for the Tavily CLI & agent skills)* — check with `node -v`
4. **Git** — check with `git --version`
5. Three free API keys:
   - **Tavily API key** from https://app.tavily.com (starts with `tvly-...`)
   - **Groq API key** from https://console.groq.com (starts with `gsk_...`)
   - **Firecrawl API key** from https://www.firecrawl.dev (starts with `fc-...`)

> **Important naming note:** We use **Groq** (`groq.com`, key prefix `gsk_`, model `openai/gpt-oss-20b`), **not** xAI Grok (`xai-`).

---

## Step 2 — Initialize the Project & Clean Boilerplate

Create the project folder with `uv` and remove the default hello-world stub:

```powershell
mkdir search_agent
cd search_agent
uv init
Remove-Item main.py
```

This creates `.python-version`, `pyproject.toml`, and `README.md`.

---

## Step 3 — Install Dependencies

Install the exact packages the project uses:

```powershell
uv add langgraph tavily-python python-dotenv langchain-groq firecrawl
```

What each package does:
| Package | Purpose |
| --- | --- |
| `langgraph` | Builds and runs the step-by-step agent workflow (`StateGraph`). |
| `tavily-python` | Official Python SDK for live web search and URL extraction. |
| `firecrawl` | Official Python SDK for JS-rendered scraping, site mapping, crawling, and search (`firecrawl-py` is deprecated). |
| `python-dotenv` | Loads your API keys safely from a local `.env` file. |
| `langchain-groq` | Connects LangGraph to Groq's fast hosted models (including `openai/gpt-oss-20b`). |

*(Note: Tavily and Firecrawl complement each other cleanly — **Tavily** is great for fast discovery/search snippets, while **Firecrawl** excels at turning JS-heavy pages or full docs sites into clean Markdown via `scrape`, `map`, and `crawl`.)*

*(Optional: for terminal/agent search outside Python code, we also installed `@tavily/cli` globally with `npm install -g @tavily/cli`, authenticated via `tvly login --no-browser`, and verified with `tvly auth --json` and `tvly search "Tavily Search API" --max-results 2 --json`. Your Python app itself uses `tavily-python`, not the CLI.)*

---

## Step 4 — Set Up `.gitignore` and `.env` (Keep Secrets Safe!)

Before writing code or pushing to Git:

1. Create `.gitignore` at the project root so Python caches, `.venv/`, local DBs, logs, and `.env` are **never** pushed to GitHub.
   Key rule inside `.gitignore`:
   ```gitignore
   .env
   .env.*
   !.env.example
   ```
   - `.env` holds your **real** API keys and is **ignored** by Git.
   - `.env.example` holds **fake placeholders only** and **is** committed so other developers know which variables to set.

2. Create `.env.example`:
   ```env
   # Tavily (https://app.tavily.com)
   TAVILY_API_KEY=your-tavily-api-key-here
   TAVILY_SEARCH_DEPTH=basic
   TAVILY_MAX_RESULTS=5

   # Groq (https://console.groq.com)
   GROQ_API_KEY=your-groq-api-key-here
   GROQ_MODEL=openai/gpt-oss-20b
   GROQ_TEMPERATURE=0.2

   # Firecrawl (https://www.firecrawl.dev)
   FIRECRAWL_API_KEY=your-firecrawl-api-key-here
   ```

3. Copy `.env.example` to `.env` and paste your **real** keys into `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```

4. Double-check Git ignores `.env`:
   ```powershell
   git check-ignore -v .env
   ```
   You should see `.gitignore:...:.env	.env`.

> **Security tip:** Never paste real API keys into `.env.example`, Python files, READMEs, or commits. If you ever accidentally put a key in `.env.example`, move it to `.env` immediately and reset `.env.example` back to placeholders.

---

## Step 5 — Organize the `src/` Folder Structure

Create this clean, modular package layout:

```text
search_agent/
├── src/
│   └── search_agent/
│       ├── __init__.py
│       ├── config/
│       │   ├── __init__.py
│       │   ├── settings.py        # Reads & validates .env variables
│       │   └── customize.py       # Loads & validates customization.md; builds prompts
│       ├── llm/
│       │   ├── __init__.py
│       │   └── client.py          # Creates ChatGroq model
│       ├── schemas/
│       │   ├── __init__.py
│       │   └── responses.py       # Pydantic RouteDecision & AgentResponse
│       ├── state/
│       │   ├── __init__.py
│       │   └── agent_state.py     # TypedDict schema passed between nodes
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── tavily_tool.py     # Tavily search_web() & extract_urls()
│       │   └── firecrawl_tool.py  # Firecrawl scrape/map/crawl/search
│       ├── nodes/
│       │   ├── __init__.py
│       │   ├── router_node.py     # Picks tool/direct route & output format
│       │   ├── chat_node.py       # Handles greetings, capabilities & follow-ups
│       │   ├── search_node.py     # Tavily search node
│       │   ├── firecrawl_node.py  # Firecrawl scrape/map/crawl nodes
│       │   └── answer_node.py     # Returns schema-validated response
│       ├── formatters/
│       │   ├── __init__.py
│       │   └── response_formatter.py  # Adaptive Markdown/table/JSON renderer
│       ├── graph/
│       │   ├── __init__.py
│       │   └── workflow.py        # Wires & compiles the LangGraph pipeline
│       └── main.py                # Command-line entrypoint
├── .env                           # Real API keys (gitignored)
├── .env.example                   # Safe placeholder template
├── .gitignore
├── .python-version
├── customization.md               # Plain-English agent customization (no Python edits!)
├── docs.md                        # You are reading this!
├── message_to_developers.md       # Quick onboarding & customization guide
├── pyproject.toml
├── README.md
└── uv.lock
```

---

## Step 6 — Configure `pyproject.toml` for `src/` Layout

In `pyproject.toml`, add a build system (`hatchling`) and a CLI command (`search-agent`):

```toml
[project]
name = "search-agent"
version = "0.1.0"
description = "Search agent built with LangGraph, Tavily, Firecrawl, and Groq (openai/gpt-oss-20b)."
readme = "README.md"
requires-python = ">=3.14"
dependencies = [
    "firecrawl>=4.63.0",
    "langchain-groq>=1.2.1",
    "langgraph>=1.3.6",
    "python-dotenv>=1.2.5",
    "tavily-python>=0.8.5",
]

[project.scripts]
search-agent = "search_agent.main:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/search_agent"]
```

Why this matters: running `uv sync` installs `search_agent` cleanly in editable mode, so you can import from anywhere (like `from search_agent.tools import search_web`) and run `uv run search-agent "..."` directly.

---

## Step 7 — Build Each Module in Order

Build from the bottom up so each layer only depends on layers below it:

### 1. Configuration & Capabilities — `src/search_agent/config/`
- `settings.py`:
  - Loads `.env` relative to the project root (`Path(__file__).resolve().parents[3] / ".env"`), so it works even if you run Python from a different folder.
  - Validates values (`TAVILY_SEARCH_DEPTH`, positive `TAVILY_MAX_RESULTS`, `GROQ_TEMPERATURE` between `0.0` and `2.0`).
  - Reads `FIRECRAWL_API_KEY` (with a fallback for lowercase `firecrawl_api_key`).
  - Exports a cached, immutable `Settings` object via `get_settings()`.
  - **Rule:** No other file reads `os.getenv(...)` directly.
- `customize.py`:
  - Dynamically loads and validates root **[customization.md](customization.md)** (no Python edits required to customize name, style, custom instructions, default format, memory size, or tool limits).
  - Falls back to safe built-in defaults if `customization.md` is missing, and builds system prompts (`build_router_prompt`, `build_direct_chat_prompt`, `build_answer_prompt`).

### 2. LLM Client — `src/search_agent/llm/client.py`
- `get_chat_model()` checks that `GROQ_API_KEY` is set (fail-fast clear error if missing) and returns a cached `ChatGroq` instance configured with `GROQ_MODEL` (`openai/gpt-oss-20b`), `GROQ_TEMPERATURE`, `timeout=30`, and `max_retries=2`.

### 3. Structured Schemas & Shared State
- `src/search_agent/schemas/responses.py` defines Pydantic contracts enforced via Groq `with_structured_output(..., method="json_schema")`:
  - `RouteDecision`: chooses `route` (`direct_chat`, `tavily_search`, `firecrawl_scrape`, `firecrawl_map`, `firecrawl_crawl`), `response_format` (`direct_answer`, `summary`, `bullet_list`, `comparison_table`, `detailed_report`, `json`), `search_query`, and `reason`.
  - `AgentResponse` & `KeyPoint`: guarantees structured, grounded output (`title`, `summary`, `key_points`, `table_headers`, `table_rows`, `details`, `next_actions`, `citations_used`).
- `src/search_agent/state/agent_state.py` defines `SearchResult`, `ChatMessage`, and `AgentState` (including `chat_history`, `route_reason`, `response_format`, and `structured_response`) shared across all LangGraph nodes.

### 4. Search & Scraping Tools — `src/search_agent/tools/`
- `tavily_tool.py` wraps the official `tavily.TavilyClient` SDK:
  - `get_tavily_client()` — fails cleanly with a helpful message if `TAVILY_API_KEY` is missing.
  - `search_web(query, ...)` — runs live search using settings defaults unless overridden.
  - `extract_urls(urls)` — helper ready for extracting full text from known URLs later.
- `firecrawl_tool.py` wraps the official `firecrawl.Firecrawl` SDK (v4+):
  - `get_firecrawl_client()` — reads `FIRECRAWL_API_KEY` (standard uppercase recommended; also accepts lowercase `firecrawl_api_key`).
  - `scrape_url(url, ...)` — converts any single URL (including JS-heavy pages) into clean Markdown/HTML.
  - `map_site(url, limit=25, search=None)` — discovers URLs across a website quickly.
  - `crawl_site(url, limit=10, ...)` — recursively scrapes multiple pages of a site.
  - `search_firecrawl(query, limit=5)` — web search via Firecrawl.

### 5. Graph Nodes — `src/search_agent/nodes/`
Each node takes `state: AgentState` and returns a dictionary with **only** the keys it updates:
- `router_node.py` (`route_request`) — uses Groq structured output, verified capabilities, and recent `chat_history` to choose the route (`direct_chat`, `tavily_search`, `firecrawl_scrape`, `firecrawl_map`, or `firecrawl_crawl`) and `response_format`. Extracts real URLs via regex (safety guard: never calls Firecrawl without a real URL) and resolves pronouns like `"it"` from recent turns.
- `chat_node.py` (`direct_chat_node`) — handles greetings, identity/capability/limit questions, and conversational follow-ups with zero web API calls, grounded in `customize.py`.
- `search_node.py` (`web_search`) — calls Tavily `search_web()`, normalizes results, and deduplicates source URLs.
- `firecrawl_node.py` — provides `firecrawl_scrape_node`, `firecrawl_map_node` (one `SearchResult` per URL so citations align 1-to-1), and `firecrawl_crawl_node` with safe limits (`12,000` chars per single scrape, `25` links for map, `5` pages max at `3,000` chars/page for crawl).
- `answer_node.py` (`write_answer`) — formats numbered sources (`[1]`, `[2]`, ...) and asks Groq to return a grounded, schema-validated `AgentResponse` in an executive tone, quoting exact pricing/limits and suggesting 2–3 `next_actions`.

### 6. Graph Wiring — `src/search_agent/graph/workflow.py`
- `build_graph()` creates a `StateGraph(AgentState)`, adds `route_request`, `direct_chat` (`→ END`), the 4 web tool nodes (`→ write_answer → END`), connects them with `add_conditional_edges(...)`, and compiles the graph.
- `run_search_agent(question, chat_history=None)` validates non-empty input and invokes the compiled graph.

### 7. Output Formatter & CLI — `src/search_agent/formatters/` & `main.py`
- `response_formatter.py` renders `AgentState["structured_response"]` into clean Markdown (`direct_answer`, `summary`, `bullet_list`, `comparison_table`, `detailed_report`) with `Suggested Next Steps:`, or valid indented JSON when `response_format == "json"`.
- `main.py` supports both one-shot CLI queries (`uv run search-agent "..."`) and an interactive multi-turn session (`uv run search-agent`, keeping the last 12 messages / 6 turns; type `exit` or `quit` to stop).

*(Every package folder has a small `__init__.py` that cleanly re-exports its public functions so imports stay short and readable.)*

---

## Step 8 — Install & Run

From inside `search_agent/`:

```powershell
# 1. Sync environment & register the editable package
uv sync

# 2. Verify Python, .env, and API keys (never prints secret values)
uv run search-agent --check

# 3. Capabilities / limits (routes to direct_chat — zero web calls)
uv run search-agent "What can you do, and what are your limits?"

# 4. General question (routes to Tavily)
uv run search-agent "What is LangGraph and when should I use it?"

# 5. Comparison table (routes to Tavily + comparison_table)
uv run search-agent "Compare Tavily vs Firecrawl for AI agents"

# 6. Specific URL as JSON (routes to Firecrawl scrape + json)
uv run search-agent "Return as JSON the main features of https://www.firecrawl.dev/"

# 7. Site map & bounded crawl (Firecrawl)
uv run search-agent "Map the main pages on https://www.firecrawl.dev/"
uv run search-agent "Crawl https://www.firecrawl.dev/ and summarize the main features"

# 8. Interactive multi-turn session (keeps last 6 turns in memory)
uv run search-agent
```

### Quick Verification Commands

Verify `.env` keys load (without printing any secrets):
```powershell
uv run python -c "from search_agent.config import get_settings; s = get_settings(); print('model:', s.groq_model, 'tavily:', bool(s.tavily_api_key), 'groq:', bool(s.groq_api_key), 'firecrawl:', bool(s.firecrawl_api_key))"
```

Verify Tavily search alone:
```powershell
uv run python -c "from search_agent.tools import search_web; r = search_web('LangGraph', max_results=2); print('results:', len(r.get('results', [])))"
```

---

## Common Errors & Fixes

| Error | Cause | Fix |
| --- | --- | --- |
| `TAVILY_API_KEY is not set` | Missing `.env` or empty key | Copy `.env.example` to `.env` and add your `tvly-...` key. |
| `GROQ_API_KEY is not set` | Missing Groq key in `.env` | Add your `gsk_...` key from https://console.groq.com to `.env`. |
| `FIRECRAWL_API_KEY is not set` | Missing Firecrawl key in `.env` | Add your `fc-...` key from https://www.firecrawl.dev to `.env`. |
| `AuthenticationError` / `401` from Groq | Wrong key (e.g. xAI Grok key instead of Groq) | Make sure the key comes from **Groq** (`console.groq.com`) and starts with `gsk_`. |
| `ModuleNotFoundError: No module named 'search_agent'` | Package not synced | Run `uv sync` inside `search_agent/`. |
| `.env` shows up in `git status` | Missing ignore rule or previously tracked | Check `.gitignore` has `.env`; if already tracked, run `git rm --cached .env`. |

---

## Step 9 — Next Ideas to Explore

Once this baseline runs smoothly, easy upgrades fit cleanly into the existing folders:
1. **Unit tests** in `tests/` (mocking `search_web` and `get_chat_model` so tests run offline with zero API cost).
2. **Conditional routing** in `graph/workflow.py` (e.g., retry with a broader query if Tavily returns 0 results).
3. **URL extraction** using the existing `extract_urls()` tool for deeper reading on top hits.
4. **Persistent memory** using a LangGraph SQLite checkpointer (current memory lasts for one interactive CLI session only).
5. **HTTP API / web UI** (e.g., FastAPI wrapping `run_search_agent()` and returning `structured_response`).
