# Search Agent

A clean, modular web search agent built with **LangGraph**, **Tavily**, **Firecrawl**, and **Groq (`openai/gpt-oss-20b`)**.

> New to this project? Read [docs.md](docs.md) for a beginner-friendly, step-by-step guide to build and run it from scratch on your own system.

## Workflow

```text
                         ┌──► tavily_search    ──┐
                         ├──► firecrawl_scrape ──┤
START ──► route_request ─┼──► firecrawl_map    ──┼──► write_answer (Groq) ──► END
                         └──► firecrawl_crawl  ──┘
```

- General questions → **Tavily** (`tavily_search`)
- Single URL to read/scrape/summarize → **Firecrawl** (`firecrawl_scrape`)
- Website URL discovery/mapping → **Firecrawl** (`firecrawl_map`)
- Multi-page site crawl (capped at 5 pages) → **Firecrawl** (`firecrawl_crawl`)

### Adaptive Structured Output Formats
The router also picks the output format automatically from your prompt (validated with Pydantic `json_schema`):
- `direct_answer`, `summary`, `bullet_list`, `comparison_table`, `detailed_report`, or `json`

## Project Structure

```text
search_agent/
├── src/
│   └── search_agent/
│       ├── config/
│       │   └── settings.py      # Environment loading & validated config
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
│       │   ├── router_node.py     # Picks tool route & output format
│       │   ├── search_node.py     # Executes Tavily search & collects sources
│       │   ├── firecrawl_node.py  # Firecrawl scrape/map/crawl nodes (bounded)
│       │   └── answer_node.py     # Returns schema-validated grounded response
│       ├── formatters/
│       │   └── response_formatter.py  # Renders structured output (table/bullets/report/JSON)
│       ├── graph/
│       │   └── workflow.py      # Compiles & runs the LangGraph pipeline
│       └── main.py              # CLI entrypoint
├── .env.example                 # Safe environment variable template
├── .gitignore
├── .python-version
├── docs.md                      # Step-by-step beginner guide
├── pyproject.toml
└── uv.lock
```

## Quick Start

1. Install dependencies:
   ```powershell
   uv sync
   ```
2. Copy `.env.example` to `.env` and add your keys:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Run the agent:
   ```powershell
   uv run search-agent "What is LangGraph?"
   ```
