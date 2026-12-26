# Search Agent — Step-by-Step Beginner Guide

This guide walks you through **every step** we took to build this **LangGraph + Tavily + Groq (`openai/gpt-oss-20b`)** search agent from scratch—so you can read, understand, and rebuild the exact same project on your own computer.

---

## How the Agent Works

When you ask a question, the agent runs a clean 3-step LangGraph workflow:

```text
Your Question
     │
     ▼
1. plan_query   (Groq: openai/gpt-oss-20b)
   Rewrites your question into a focused web search query.
     │
     ▼
2. web_search   (Tavily Python SDK)
   Searches the live web and collects titles, URLs, and summaries.
     │
     ▼
3. write_answer (Groq: openai/gpt-oss-20b)
   Writes a clear answer grounded ONLY in the search results,
   with inline citations like [1], [2].
     │
     ▼
Final Answer + Source URLs
```

Why split it into 3 nodes instead of one big script?
- Each file has **one clear job** (easy to read, debug, and change).
- Swapping Groq for another LLM later only changes `llm/client.py`.
- Swapping Tavily for another search API only changes `tools/tavily_tool.py`.

---

## Step 1 — Prerequisites

Install these on your machine first:
1. **Python 3.14+** — check with `python --version`
2. **uv** (fast Python package & environment manager) — check with `uv --version`
3. **Node.js 20.1+** *(optional, only needed for the Tavily CLI & agent skills)* — check with `node -v`
4. **Git** — check with `git --version`
5. Two free API keys:
   - **Tavily API key** from https://app.tavily.com (starts with `tvly-...`)
   - **Groq API key** from https://console.groq.com (starts with `gsk_...`)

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
uv add langgraph tavily-python python-dotenv langchain-groq
```

What each package does:
| Package | Purpose |
| --- | --- |
| `langgraph` | Builds and runs the step-by-step agent workflow (`StateGraph`). |
| `tavily-python` | Official Python SDK for live web search and URL extraction. |
| `python-dotenv` | Loads your API keys safely from a local `.env` file. |
| `langchain-groq` | Connects LangGraph to Groq's fast hosted models (including `openai/gpt-oss-20b`). |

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
│       │   └── settings.py        # Reads & validates .env variables
│       ├── llm/
│       │   ├── __init__.py
│       │   └── client.py          # Creates ChatGroq model & extracts text
│       ├── state/
│       │   ├── __init__.py
│       │   └── agent_state.py     # TypedDict schema passed between nodes
│       ├── tools/
│       │   ├── __init__.py
│       │   └── tavily_tool.py     # Tavily search_web() & extract_urls()
│       ├── nodes/
│       │   ├── __init__.py
│       │   ├── query_node.py      # Step 1: plan_query
│       │   ├── search_node.py     # Step 2: web_search
│       │   └── answer_node.py     # Step 3: write_answer
│       ├── graph/
│       │   ├── __init__.py
│       │   └── workflow.py        # Wires & compiles the LangGraph pipeline
│       └── main.py                # Command-line entrypoint
├── .env                           # Real API keys (gitignored)
├── .env.example                   # Safe placeholder template
├── .gitignore
├── .python-version
├── docs.md                        # You are reading this!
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
description = "Search agent built with LangGraph, Tavily, and Groq (openai/gpt-oss-20b)."
readme = "README.md"
requires-python = ">=3.14"
dependencies = [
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

### 1. Configuration — `src/search_agent/config/settings.py`
- Loads `.env` relative to the project root (`Path(__file__).resolve().parents[3] / ".env"`), so it works even if you run Python from a different folder.
- Validates values (`TAVILY_SEARCH_DEPTH`, positive `TAVILY_MAX_RESULTS`, `GROQ_TEMPERATURE` between `0.0` and `2.0`).
- Exports a cached, immutable `Settings` object via `get_settings()`.
- **Rule:** No other file reads `os.getenv(...)` directly.

### 2. LLM Client — `src/search_agent/llm/client.py`
- `get_chat_model()` checks that `GROQ_API_KEY` is set (fail-fast clear error if missing) and returns a cached `ChatGroq` instance configured with `GROQ_MODEL` (`openai/gpt-oss-20b`), `GROQ_TEMPERATURE`, `timeout=30`, and `max_retries=2`.
- `extract_message_text(message)` safely extracts plain text from LangChain responses (whether string or structured content blocks).

### 3. Shared State — `src/search_agent/state/agent_state.py`
- Defines two `TypedDict` types:
  - `SearchResult`: `title`, `url`, `content`
  - `AgentState`: `question`, `search_query`, `search_results`, `answer`, `sources`
- This is the contract every LangGraph node reads from and writes to.

### 4. Search Tool — `src/search_agent/tools/tavily_tool.py`
- Wraps the official `tavily.TavilyClient` SDK:
  - `get_tavily_client()` — fails cleanly with a helpful message if `TAVILY_API_KEY` is missing.
  - `search_web(query, ...)` — runs live search using settings defaults unless overridden.
  - `extract_urls(urls)` — helper ready for extracting full text from known URLs later.

### 5. Graph Nodes — `src/search_agent/nodes/`
Each node takes `state: AgentState` and returns a dictionary with **only** the keys it updates:
- `query_node.py` (`plan_query`) — uses Groq to turn a user question into one concise search query (falls back to the original question if the model returns empty text).
- `search_node.py` (`web_search`) — calls `search_web()`, normalizes results, and deduplicates source URLs.
- `answer_node.py` (`write_answer`) — formats numbered sources (`[1]`, `[2]`, ...) and asks Groq to answer using **only** those sources with inline citations.

### 6. Graph Wiring — `src/search_agent/graph/workflow.py`
- `build_graph()` creates a `StateGraph(AgentState)`, adds the 3 nodes, connects:
  `START → plan_query → web_search → write_answer → END`, and compiles it.
- `run_search_agent(question)` validates non-empty input and invokes the compiled graph.

### 7. CLI Entrypoint — `src/search_agent/main.py`
- Reads your question from command-line arguments (or prompts interactively if omitted).
- Prints the refined `Search Query`, the cited `Answer`, and the numbered `Sources`.

*(Every package folder has a small `__init__.py` that cleanly re-exports its public functions so imports stay short and readable.)*

---

## Step 8 — Install & Run

From inside `search_agent/`:

```powershell
# 1. Sync environment & register the editable package
uv sync

# 2. Run with a question argument
uv run search-agent "What is LangGraph and when should I use it?"

# 3. Or run interactively
uv run search-agent
```

### Quick Verification Commands

Verify `.env` keys load (without printing any secrets):
```powershell
uv run python -c "from search_agent.config import get_settings; s = get_settings(); print('model:', s.groq_model, 'has_tavily:', bool(s.tavily_api_key), 'has_groq:', bool(s.groq_api_key))"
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
| `AuthenticationError` / `401` from Groq | Wrong key (e.g. xAI Grok key instead of Groq) | Make sure the key comes from **Groq** (`console.groq.com`) and starts with `gsk_`. |
| `ModuleNotFoundError: No module named 'search_agent'` | Package not synced | Run `uv sync` inside `search_agent/`. |
| `.env` shows up in `git status` | Missing ignore rule or previously tracked | Check `.gitignore` has `.env`; if already tracked, run `git rm --cached .env`. |

---

## Step 9 — Next Ideas to Explore

Once this baseline runs smoothly, easy upgrades fit cleanly into the existing folders:
1. **Unit tests** in `tests/` (mocking `search_web` and `get_chat_model` so tests run offline with zero API cost).
2. **Conditional routing** in `graph/workflow.py` (e.g., retry with a broader query if Tavily returns 0 results).
3. **URL extraction** using the existing `extract_urls()` tool for deeper reading on top hits.
4. **Streaming responses** or conversation memory with a LangGraph checkpointer.
