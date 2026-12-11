"""Data models used by the website audit tool."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Status = Literal["pass", "warn", "fail", "info"]
Priority = Literal["high", "medium", "low", "none"]


@dataclass(slots=True)
class Check:
    """One scored audit check."""

    id: str
    category: str
    title: str
    status: Status
    points: float
    max_points: float
    message: str
    recommendation: str = ""
    priority: Priority = "none"

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


@dataclass(slots=True)
class PageData:
    """Structured data extracted from one HTML document."""

    source: str
    source_type: Literal["url", "file"]
    final_url: str | None = None
    status_code: int | None = None
    response_time_ms: float | None = None
    content_type: str | None = None
    page_size_bytes: int = 0
    lang: str = ""
    title: str = ""
    meta: dict[str, str] = field(default_factory=dict)
    canonical: str = ""
    headings: list[dict[str, Any]] = field(default_factory=list)
    images: list[dict[str, str]] = field(default_factory=list)
    links: list[dict[str, str]] = field(default_factory=list)
    element_ids: set[str] = field(default_factory=set)
    text_word_count: int = 0

    def summary(self) -> dict[str, Any]:
        """Return page facts that are useful in reports."""
        return {
            "source": self.source,
            "source_type": self.source_type,
            "final_url": self.final_url,
            "status_code": self.status_code,
            "response_time_ms": self.response_time_ms,
            "content_type": self.content_type,
            "page_size_bytes": self.page_size_bytes,
            "lang": self.lang,
            "title": self.title,
            "title_length": len(self.title),
            "meta_description": self.meta.get("description", ""),
            "meta_description_length": len(self.meta.get("description", "")),
            "canonical": self.canonical,
            "heading_count": len(self.headings),
            "image_count": len(self.images),
            "images_missing_alt": sum(not image.get("alt", "").strip() for image in self.images),
            "link_count": len(self.links),
            "text_word_count": self.text_word_count,
        }


@dataclass(slots=True)
class AuditResult:
    """Complete result for one audited page."""

    page: PageData
    checks: list[Check]
    score: int
    category_scores: dict[str, int]
    recommendations: list[dict[str, str]]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable audit result."""
        return {
            "score": self.score,
            "category_scores": self.category_scores,
            "page": self.page.summary(),
            "checks": [check.to_dict() for check in self.checks],
            "recommendations": self.recommendations,
        }
