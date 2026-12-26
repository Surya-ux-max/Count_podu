from typing import Literal

from pydantic import BaseModel, Field

RouteName = Literal[
    "tavily_search",
    "firecrawl_scrape",
    "firecrawl_map",
    "firecrawl_crawl",
]

ResponseFormat = Literal[
    "direct_answer",
    "summary",
    "bullet_list",
    "comparison_table",
    "detailed_report",
    "json",
]


class RouteDecision(BaseModel):
    """Structured routing decision inferred from the user's request."""

    route: RouteName = Field(
        description="Which web tool to run based on the user's request and presence of a URL."
    )
    response_format: ResponseFormat = Field(
        description="Best output format matching the user's intent or explicit formatting request."
    )
    search_query: str = Field(
        default="",
        description="Concise effective web search query when route is tavily_search; empty otherwise.",
    )
    reason: str = Field(
        description="One short sentence explaining why this route and output format were chosen."
    )


class KeyPoint(BaseModel):
    """A single grounded point with optional 1-based source citation numbers."""

    label: str = Field(description="Short bold-style heading or item name.")
    detail: str = Field(description="Concise factual detail supported by the sources.")
    citations: list[int] = Field(
        default_factory=list,
        description="1-based source numbers supporting this point (e.g. [1, 2]).",
    )


class AgentResponse(BaseModel):
    """Structured, grounded answer returned by the agent."""

    format: ResponseFormat = Field(description="The chosen response format.")
    title: str = Field(description="Short clear title for the response.")
    summary: str = Field(
        description="Direct answer or concise executive summary grounded in the sources."
    )
    key_points: list[KeyPoint] = Field(
        default_factory=list,
        description="Structured bullet points, steps, or feature breakdowns.",
    )
    table_headers: list[str] = Field(
        default_factory=list,
        description="Column headers when format is comparison_table; otherwise empty.",
    )
    table_rows: list[list[str]] = Field(
        default_factory=list,
        description="Data rows matching table_headers when format is comparison_table; otherwise empty.",
    )
    details: str = Field(
        default="",
        description="Optional expanded prose (used primarily for detailed_report).",
    )
    citations_used: list[int] = Field(
        default_factory=list,
        description="All 1-based source numbers referenced in the response.",
    )
