import json
from typing import Any

from search_agent.state import AgentState


def _format_citations(citations: list[int]) -> str:
    if not citations:
        return ""
    unique = list(dict.fromkeys(citations))
    return " " + "".join(f"[{num}]" for num in unique)


def _format_table(headers: list[str], rows: list[list[str]]) -> str:
    if not headers or not rows:
        return ""
    header_line = "| " + " | ".join(headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = []
    for row in rows:
        padded = row + [""] * max(0, len(headers) - len(row))
        body_lines.append("| " + " | ".join(str(cell) for cell in padded[: len(headers)]) + " |")
    return "\n".join([header_line, separator, *body_lines])


def _format_sources(sources: list[str]) -> str:
    if not sources:
        return ""
    lines = ["Sources:"]
    for index, url in enumerate(sources, start=1):
        lines.append(f"[{index}] {url}")
    return "\n".join(lines)


def format_agent_output(state: AgentState) -> str:
    """Render the structured AgentState response according to its chosen format."""
    route = state.get("route", "tavily_search")
    response_format = state.get("response_format", "summary")
    sources = state.get("sources", [])
    structured: dict[str, Any] = state.get("structured_response") or {}

    if response_format == "json":
        payload = {
            "route": route,
            "route_reason": state.get("route_reason", ""),
            "response_format": response_format,
            "search_query": state.get("search_query", "") if route == "tavily_search" else "",
            "target_url": state.get("target_url", ""),
            "response": structured,
            "sources": sources,
        }
        return json.dumps(payload, indent=2, ensure_ascii=False)

    sections: list[str] = []

    meta_lines = [f"Route: {route}", f"Format: {response_format}"]
    if state.get("route_reason"):
        meta_lines.append(f"Reason: {state['route_reason']}")
    if route == "tavily_search" and state.get("search_query"):
        meta_lines.append(f"Search Query: {state['search_query']}")
    elif state.get("target_url"):
        meta_lines.append(f"Target URL: {state['target_url']}")
    sections.append("\n".join(meta_lines))

    title = (structured.get("title") or "").strip()
    summary = (structured.get("summary") or "").strip()
    key_points = structured.get("key_points") or []
    headers = structured.get("table_headers") or []
    rows = structured.get("table_rows") or []
    details = (structured.get("details") or "").strip()
    next_actions = [a.strip() for a in (structured.get("next_actions") or []) if a and a.strip()]

    if title:
        sections.append(f"## {title}")
    if summary:
        sections.append(summary)

    if response_format != "direct_answer":
        if response_format == "comparison_table" and headers and rows:
            sections.append(_format_table(headers, rows))

        if key_points:
            bullet_lines = [
                f"- **{point['label']}**: {point['detail']}{_format_citations(point.get('citations') or [])}"
                for point in key_points
            ]
            sections.append("\n".join(bullet_lines))

        if details and response_format in {"detailed_report", "summary"}:
            sections.append(details)

    sources_block = _format_sources(sources)
    if sources_block:
        sections.append(sources_block)

    if next_actions and response_format != "direct_answer":
        next_lines = ["Suggested Next Steps:"] + [f"- {step}" for step in next_actions[:3]]
        sections.append("\n".join(next_lines))

    return "\n\n".join(sections)
