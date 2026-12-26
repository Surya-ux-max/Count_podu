# Search Agent

A clean, modular web search agent built with **LangGraph**, **Tavily**, and **Groq (`openai/gpt-oss-20b`)**.

> New to this project? Read [docs.md](docs.md) for a beginner-friendly, step-by-step guide to build and run it from scratch on your own system.

## Workflow

```text
START ──► plan_query (Groq) ──► web_search (Tavily) ──► write_answer (Groq) ──► END
```

## Project Structure

```text
search_agent/
├── src/
│   └── search_agent/
│       ├── config/
│       │   └── settings.py      # Environment loading & validated config
│       ├── llm/
│       │   └── client.py        # Groq ChatGroq factory & response helper
│       ├── state/
│       │   └── agent_state.py   # Shared LangGraph state definitions
│       ├── tools/
│       │   └── tavily_tool.py   # Official Tavily Python SDK wrapper
│       ├── nodes/
│       │   ├── query_node.py    # Turns user question into a sharp web query
│       │   ├── search_node.py   # Executes Tavily search & collects sources
│       │   └── answer_node.py   # Writes a grounded, cited answer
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
