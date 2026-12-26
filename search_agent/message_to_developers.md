# Message to Developers

Welcome! This repository is built so you can clone it and launch your own custom web-research agent in minutes—**no Python edits required.**

## You Only Need to Edit 2 Files (Both in the Project Root)

| File | What You Change |
| --- | --- |
| **1. `.env`** *(copied from `.env.example`)* | Your API keys (`GROQ_API_KEY`, `TAVILY_API_KEY`, `FIRECRAWL_API_KEY`) and model settings (`GROQ_MODEL`, `GROQ_TEMPERATURE`, `TAVILY_SEARCH_DEPTH`, `TAVILY_MAX_RESULTS`). |
| **2. `customization.md`** | Plain-English agent name, behavior/style, custom instructions, default output format, session memory size, and tool limits. |

Changes in `customization.md` take effect automatically the next time you run `search-agent`.

## Quick Setup

```bash
git clone https://github.com/Surya-ux-max/Count_podu.git
cd Count_podu/search_agent
uv sync
```

Copy `.env.example` to `.env`:
- **Windows PowerShell:** `Copy-Item .env.example .env`
- **macOS / Linux:** `cp .env.example .env`

Fill in your keys in `.env`, optionally edit `customization.md`, then run:

```bash
uv run search-agent --check   # Verifies Python, .env, customization.md & API keys
uv run search-agent           # Starts interactive multi-turn session
```

## Ready-to-Use Recipes for `customization.md`

Paste any of these into the `## Custom Instructions` section of `customization.md`:

- **Technical Docs Assistant:**
  ```markdown
  Prioritize official documentation URLs.
  Include short code snippets whenever sources provide them.
  ```
- **Competitor Analyst:**
  ```markdown
  When comparing products, highlight pricing, trade-offs, and ideal users.
  Prefer comparison tables over long prose.
  ```
- **Multilingual Assistant:**
  ```markdown
  Always reply in Tamil unless the user explicitly asks for English.
  ```

## Guidelines Before You Commit Changes

1. **Never commit `.env`.** Keep only placeholders in `.env.example` (`.gitignore` already blocks `.env`).
2. **Respect credit guardrails.** Adjust `crawl_max_pages`, `scrape_max_chars`, and `map_max_links` in `customization.md` thoughtfully so you don't burn API credits or exceed context limits.
3. **Keep layers clean.** If you extend the code, add new tools in `tools/`, new workflow steps in `nodes/`, and output shapes in `schemas/`—don't dump logic into `main.py`.
4. **Update `docs.md` if you change architecture** so the next developer stays productive.

## Where to Go Next

- **Full architecture & beginner step-by-step guide:** [docs.md](docs.md)
- **Quick start & project overview:** [README.md](README.md)
- **Plain-English customization file:** [customization.md](customization.md)
