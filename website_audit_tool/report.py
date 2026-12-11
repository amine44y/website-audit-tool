"""JSON and Markdown report rendering."""

from __future__ import annotations

import json
from pathlib import Path

from .models import AuditResult

_STATUS_LABEL = {"pass": "PASS", "warn": "WARN", "fail": "FAIL", "info": "INFO"}


def render_json(result: AuditResult) -> str:
    """Render an audit result as formatted JSON."""
    return json.dumps(result.to_dict(), indent=2, ensure_ascii=False) + "\n"


def render_markdown(result: AuditResult) -> str:
    """Render an audit result as a readable Markdown report."""
    page = result.page.summary()
    lines = [
        "# Website Audit Report",
        "",
        f"**Source:** `{page['source']}`  ",
        f"**Overall score:** **{result.score}/100**",
        "",
        "## Category scores",
        "",
        "| Category | Score |",
        "|---|---:|",
    ]
    lines.extend(f"| {category} | {score}/100 |" for category, score in result.category_scores.items())
    lines.extend(
        [
            "",
            "## Page summary",
            "",
            f"- Title: {page['title'] or '(missing)'} ({page['title_length']} characters)",
            f"- Meta description: {page['meta_description_length']} characters",
            f"- Language: {page['lang'] or '(missing)'}",
            f"- Canonical: {page['canonical'] or '(missing)'}",
            f"- Headings: {page['heading_count']}",
            f"- Images: {page['image_count']} ({page['images_missing_alt']} missing alt text)",
            f"- Links: {page['link_count']}",
            f"- Visible words: {page['text_word_count']}",
            f"- HTML size: {page['page_size_bytes'] / 1024:.1f} KB",
        ]
    )
    if page["response_time_ms"] is not None:
        lines.append(f"- Fetch time: {page['response_time_ms']:.0f} ms")
    if page["status_code"] is not None:
        lines.append(f"- HTTP status: {page['status_code']}")

    lines.extend(["", "## Checks", "", "| Status | Category | Check | Points | Finding |", "|---|---|---|---:|---|"])
    for check in result.checks:
        finding = check.message.replace("|", "\\|")
        lines.append(
            f"| {_STATUS_LABEL[check.status]} | {check.category} | {check.title} | "
            f"{check.points:g}/{check.max_points:g} | {finding} |"
        )

    lines.extend(["", "## Prioritized recommendations", ""])
    if result.recommendations:
        for index, item in enumerate(result.recommendations, start=1):
            lines.append(
                f"{index}. **{item['priority'].title()} — {item['check']} ({item['category']}):** "
                f"{item['recommendation']}"
            )
    else:
        lines.append("No recommendations. All scored checks passed.")

    lines.extend(
        [
            "",
            "## Scope note",
            "",
            "This is a single-page static HTML audit. It does not crawl the site, execute JavaScript, "
            "check external link destinations, or replace browser-based accessibility and performance testing.",
            "",
        ]
    )
    return "\n".join(lines)


def write_reports(result: AuditResult, output_dir: Path) -> tuple[Path, Path]:
    """Write JSON and Markdown reports and return their paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "audit.json"
    markdown_path = output_dir / "audit.md"
    json_path.write_text(render_json(result), encoding="utf-8")
    markdown_path.write_text(render_markdown(result), encoding="utf-8")
    return json_path, markdown_path
