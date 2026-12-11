"""Scored SEO, accessibility, content, and performance checks."""

from __future__ import annotations

from collections import defaultdict
from urllib.parse import urljoin, urlparse

from .models import AuditResult, Check, PageData, Priority, Status

_GENERIC_LINK_TEXT = {"click here", "here", "read more", "more", "link", "this"}


def audit_page(page: PageData) -> AuditResult:
    """Run all checks against parsed page data."""
    checks = [
        _title_check(page),
        _meta_description_check(page),
        _h1_check(page),
        _heading_hierarchy_check(page),
        _image_alt_check(page),
        _link_check(page),
        _link_text_check(page),
        _viewport_check(page),
        _language_check(page),
        _canonical_check(page),
        _open_graph_check(page),
        _robots_check(page),
        _page_size_check(page),
    ]
    if page.source_type == "url":
        checks.append(_response_time_check(page))

    total = sum(check.points for check in checks)
    maximum = sum(check.max_points for check in checks)
    score = round((total / maximum) * 100) if maximum else 0

    category_totals: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for check in checks:
        category_totals[check.category][0] += check.points
        category_totals[check.category][1] += check.max_points
    category_scores = {
        category: round((points / max_points) * 100) if max_points else 0
        for category, (points, max_points) in sorted(category_totals.items())
    }

    recommendations = _recommendations(checks)
    return AuditResult(
        page=page,
        checks=checks,
        score=score,
        category_scores=category_scores,
        recommendations=recommendations,
    )


def _check(
    check_id: str,
    category: str,
    title: str,
    status: Status,
    points: float,
    max_points: float,
    message: str,
    recommendation: str = "",
) -> Check:
    priority: Priority = "none"
    if status == "fail":
        priority = "high"
    elif status == "warn":
        priority = "medium" if max_points - points >= 4 else "low"
    return Check(
        id=check_id,
        category=category,
        title=title,
        status=status,
        points=points,
        max_points=max_points,
        message=message,
        recommendation=recommendation,
        priority=priority,
    )


def _title_check(page: PageData) -> Check:
    length = len(page.title)
    if not page.title:
        return _check("title", "SEO", "Title tag", "fail", 0, 12,
                      "No title tag was found.", "Add a unique, descriptive title tag.")
    if 30 <= length <= 60:
        return _check("title", "SEO", "Title tag", "pass", 12, 12,
                      f"Title is {length} characters, within the recommended 30–60 range.")
    if 15 <= length <= 70:
        return _check("title", "SEO", "Title tag", "warn", 8, 12,
                      f"Title is {length} characters; 30–60 is usually clearer in search results.",
                      "Adjust the title toward 30–60 characters without keyword stuffing.")
    return _check("title", "SEO", "Title tag", "fail", 3, 12,
                  f"Title is {length} characters, which is likely too short or too long.",
                  "Rewrite the title to describe the page in roughly 30–60 characters.")


def _meta_description_check(page: PageData) -> Check:
    description = page.meta.get("description", "")
    length = len(description)
    if not description:
        return _check("meta_description", "SEO", "Meta description", "fail", 0, 10,
                      "No meta description was found.",
                      "Add a specific meta description that summarizes the page and its value.")
    if 120 <= length <= 160:
        return _check("meta_description", "SEO", "Meta description", "pass", 10, 10,
                      f"Meta description is {length} characters, within the recommended 120–160 range.")
    if 70 <= length <= 180:
        return _check("meta_description", "SEO", "Meta description", "warn", 7, 10,
                      f"Meta description is {length} characters; 120–160 is a practical target.",
                      "Adjust the meta description toward 120–160 characters.")
    return _check("meta_description", "SEO", "Meta description", "fail", 3, 10,
                  f"Meta description is {length} characters, which is likely too short or too long.",
                  "Rewrite the meta description in roughly 120–160 characters.")


def _h1_check(page: PageData) -> Check:
    h1s = [heading for heading in page.headings if heading["level"] == 1 and heading["text"]]
    if len(h1s) == 1:
        return _check("h1", "Content", "Single H1", "pass", 8, 8,
                      "Exactly one non-empty H1 was found.")
    if not h1s:
        return _check("h1", "Content", "Single H1", "fail", 0, 8,
                      "No non-empty H1 was found.", "Add one clear H1 that states the page topic.")
    return _check("h1", "Content", "Single H1", "warn", 4, 8,
                  f"{len(h1s)} H1 headings were found.",
                  "Keep one primary H1 and demote secondary headings to H2 or lower.")


def _heading_hierarchy_check(page: PageData) -> Check:
    if not page.headings:
        return _check("heading_hierarchy", "Accessibility", "Heading hierarchy", "fail", 0, 7,
                      "No headings were found.", "Structure the page with descriptive headings.")
    empty = sum(not heading["text"] for heading in page.headings)
    skips: list[str] = []
    previous = page.headings[0]["level"]
    for heading in page.headings[1:]:
        level = heading["level"]
        if level > previous + 1:
            skips.append(f"H{previous} → H{level}")
        previous = level
    if empty or skips:
        details = []
        if empty:
            details.append(f"{empty} empty heading(s)")
        if skips:
            details.append("skipped levels: " + ", ".join(skips))
        return _check("heading_hierarchy", "Accessibility", "Heading hierarchy", "warn", 4, 7,
                      "Heading structure needs attention: " + "; ".join(details) + ".",
                      "Use headings in logical order and remove empty headings.")
    return _check("heading_hierarchy", "Accessibility", "Heading hierarchy", "pass", 7, 7,
                  f"{len(page.headings)} headings follow a logical hierarchy.")


def _image_alt_check(page: PageData) -> Check:
    if not page.images:
        return _check("image_alt", "Accessibility", "Image alt text", "pass", 9, 9,
                      "No images were found, so no alt text is required.")
    missing = [image for image in page.images if not image.get("alt", "").strip()]
    if not missing:
        return _check("image_alt", "Accessibility", "Image alt text", "pass", 9, 9,
                      f"All {len(page.images)} images have alt text.")
    ratio = 1 - (len(missing) / len(page.images))
    points = round(9 * ratio, 1)
    status: Status = "warn" if ratio >= 0.5 else "fail"
    examples = ", ".join(image.get("src") or "(no src)" for image in missing[:3])
    return _check("image_alt", "Accessibility", "Image alt text", status, points, 9,
                  f"{len(missing)} of {len(page.images)} images are missing alt text. Examples: {examples}.",
                  "Add concise alt text to informative images; use empty alt only for decorative images.")


def _link_check(page: PageData) -> Check:
    if not page.links:
        return _check("links", "Content", "Links and anchors", "warn", 4, 8,
                      "No links were found.", "Add useful internal links where they help the reader.")

    empty = [link for link in page.links if not link.get("href", "").strip()]
    placeholder = [link for link in page.links if link.get("href", "").strip() == "#"]
    broken_anchors: list[str] = []
    base = page.final_url or page.source
    for link in page.links:
        href = link.get("href", "").strip()
        if href.startswith("#") and len(href) > 1 and href[1:] not in page.element_ids:
            broken_anchors.append(href)
        elif page.source_type == "url" and href:
            absolute = urljoin(base, href)
            parsed = urlparse(absolute)
            if parsed.fragment and parsed.netloc == urlparse(base).netloc and parsed.path == urlparse(base).path:
                if parsed.fragment not in page.element_ids:
                    broken_anchors.append(href)

    problems = len(empty) + len(placeholder) + len(broken_anchors)
    if not problems:
        return _check("links", "Content", "Links and anchors", "pass", 8, 8,
                      f"{len(page.links)} links found; no empty links or broken in-page anchors detected.")
    points = max(0.0, 8 - min(8, problems * 2))
    status: Status = "warn" if points >= 4 else "fail"
    details = []
    if empty:
        details.append(f"{len(empty)} empty href(s)")
    if placeholder:
        details.append(f"{len(placeholder)} placeholder '#' link(s)")
    if broken_anchors:
        details.append("broken anchors: " + ", ".join(sorted(set(broken_anchors))[:5]))
    return _check("links", "Content", "Links and anchors", status, points, 8,
                  f"{len(page.links)} links found; " + "; ".join(details) + ".",
                  "Fix empty/placeholder links and point anchors to existing element IDs.")


def _link_text_check(page: PageData) -> Check:
    if not page.links:
        return _check("link_text", "Accessibility", "Descriptive link text", "info", 5, 5,
                      "No links were found to evaluate.")
    weak = []
    for link in page.links:
        label = (link.get("text") or link.get("aria_label") or link.get("title") or "").strip().lower()
        if not label or label in _GENERIC_LINK_TEXT:
            weak.append(link.get("href") or "(no href)")
    if not weak:
        return _check("link_text", "Accessibility", "Descriptive link text", "pass", 5, 5,
                      "Links have descriptive text or accessible labels.")
    ratio = 1 - (len(weak) / len(page.links))
    return _check("link_text", "Accessibility", "Descriptive link text",
                  "warn" if ratio >= 0.5 else "fail", round(5 * ratio, 1), 5,
                  f"{len(weak)} link(s) have empty or generic text.",
                  "Replace generic link text such as 'click here' with a description of the destination.")


def _viewport_check(page: PageData) -> Check:
    viewport = page.meta.get("viewport", "")
    if "width=device-width" in viewport.replace(" ", "").lower():
        return _check("viewport", "Accessibility", "Responsive viewport", "pass", 6, 6,
                      "A responsive viewport meta tag is present.")
    if viewport:
        return _check("viewport", "Accessibility", "Responsive viewport", "warn", 3, 6,
                      f"Viewport is present but may not be responsive: {viewport}.",
                      "Use width=device-width, initial-scale=1 for responsive pages.")
    return _check("viewport", "Accessibility", "Responsive viewport", "fail", 0, 6,
                  "No viewport meta tag was found.",
                  "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">.")


def _language_check(page: PageData) -> Check:
    if page.lang:
        return _check("language", "Accessibility", "Document language", "pass", 5, 5,
                      f"Document language is declared as '{page.lang}'.")
    return _check("language", "Accessibility", "Document language", "fail", 0, 5,
                  "The html element has no lang attribute.",
                  "Add a lang attribute such as lang=\"en\" or lang=\"ar\" to the html element.")


def _canonical_check(page: PageData) -> Check:
    if page.canonical:
        return _check("canonical", "SEO", "Canonical URL", "pass", 6, 6,
                      f"Canonical URL is declared: {page.canonical}.")
    return _check("canonical", "SEO", "Canonical URL", "warn", 2, 6,
                  "No canonical link was found.",
                  "Add a canonical URL when the page may be reachable through multiple URLs.")


def _open_graph_check(page: PageData) -> Check:
    required = ["og:title", "og:description", "og:type", "og:image"]
    present = [key for key in required if page.meta.get(key)]
    missing = [key for key in required if not page.meta.get(key)]
    points = round(7 * len(present) / len(required), 1)
    if not missing:
        return _check("open_graph", "SEO", "Open Graph metadata", "pass", 7, 7,
                      "Open Graph title, description, type, and image are present.")
    status: Status = "warn" if present else "fail"
    return _check("open_graph", "SEO", "Open Graph metadata", status, points, 7,
                  "Missing Open Graph fields: " + ", ".join(missing) + ".",
                  "Add the missing Open Graph fields for reliable social previews.")


def _robots_check(page: PageData) -> Check:
    robots = page.meta.get("robots", "").lower()
    if not robots:
        return _check("robots", "SEO", "Robots meta", "pass", 5, 5,
                      "No restrictive robots meta tag was found.")
    if "noindex" in robots or "nofollow" in robots or "none" in robots:
        return _check("robots", "SEO", "Robots meta", "warn", 2, 5,
                      f"Robots meta restricts indexing/following: {robots}.",
                      "Confirm this restriction is intentional for a public page.")
    return _check("robots", "SEO", "Robots meta", "pass", 5, 5,
                  f"Robots meta is present without noindex/nofollow: {robots}.")


def _page_size_check(page: PageData) -> Check:
    size_kb = page.page_size_bytes / 1024
    if size_kb <= 500:
        return _check("page_size", "Performance", "HTML page size", "pass", 6, 6,
                      f"HTML document is {size_kb:.1f} KB.")
    if size_kb <= 1500:
        return _check("page_size", "Performance", "HTML page size", "warn", 4, 6,
                      f"HTML document is {size_kb:.1f} KB, which is fairly large.",
                      "Reduce inline data/scripts and move reusable assets to cacheable files.")
    return _check("page_size", "Performance", "HTML page size", "fail", 1, 6,
                  f"HTML document is {size_kb:.1f} KB, which may slow first rendering.",
                  "Reduce HTML size, inline assets, and unnecessary markup.")


def _response_time_check(page: PageData) -> Check:
    elapsed = page.response_time_ms or 0
    if elapsed <= 1000:
        return _check("response_time", "Performance", "Response time", "pass", 6, 6,
                      f"Page fetched in {elapsed:.0f} ms.")
    if elapsed <= 2500:
        return _check("response_time", "Performance", "Response time", "warn", 4, 6,
                      f"Page fetched in {elapsed:.0f} ms.",
                      "Investigate server response time, redirects, and uncached work.")
    return _check("response_time", "Performance", "Response time", "fail", 1, 6,
                  f"Page fetched in {elapsed:.0f} ms, which is slow for a single HTML document.",
                  "Profile server response time and reduce blocking work before HTML delivery.")


def _recommendations(checks: list[Check]) -> list[dict[str, str]]:
    actionable = [check for check in checks if check.status in {"fail", "warn"} and check.recommendation]
    priority_rank = {"high": 0, "medium": 1, "low": 2, "none": 3}
    actionable.sort(key=lambda check: (priority_rank[check.priority], -(check.max_points - check.points)))
    return [
        {
            "priority": check.priority,
            "category": check.category,
            "check": check.title,
            "recommendation": check.recommendation,
        }
        for check in actionable
    ]
