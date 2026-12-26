# Search Agent

Search agent built with **LangGraph** and **Tavily**.

## Project Structure

```text
search_agent/
├── src/
│   └── search_agent/
│       ├── config/
│       │   └── settings.py      # Environment loading & typed config
│       └── tools/
│           └── tavily_tool.py   # Official Tavily Python SDK wrapper
├── .env.example                 # Safe environment variable template
├── .gitignore
├── .python-version
├── pyproject.toml
└── uv.lock
```

## Setup

1. Install dependencies:
   ```powershell
   uv sync
   ```
2. Copy `.env.example` to `.env` and add your `TAVILY_API_KEY` from https://app.tavily.com:
   ```powershell
   Copy-Item .env.example .env
   ```

## Usage

- **CLI (OAuth-authenticated):** `tvly search "your query" --json`
- **Python SDK (in app code):**
  ```python
  from search_agent.tools import search_web, extract_urls
  ```
