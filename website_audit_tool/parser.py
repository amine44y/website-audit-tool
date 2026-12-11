"""HTML parsing based only on Python's standard library."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Literal

from .models import PageData

_HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
_IGNORED_TEXT_TAGS = {"script", "style", "noscript", "svg"}


class _PageParser(HTMLParser):
    """Collect the elements needed for SEO and accessibility checks."""

    def __init__(self, page: PageData) -> None:
        super().__init__(convert_charrefs=True)
        self.page = page
        self._capture: str | None = None
        self._buffer: list[str] = []
        self._current_link: dict[str, str] | None = None
        self._ignored_depth = 0
        self._text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key.lower(): (value or "") for key, value in attrs}
        tag = tag.lower()

        if tag in _IGNORED_TEXT_TAGS:
            self._ignored_depth += 1
        if attributes.get("id"):
            self.page.element_ids.add(attributes["id"])
        if tag == "html":
            self.page.lang = attributes.get("lang", "").strip()
        elif tag == "title":
            self._capture = "title"
            self._buffer = []
        elif tag == "meta":
            key = (
                attributes.get("name")
                or attributes.get("property")
                or attributes.get("http-equiv")
                or ""
            ).strip().lower()
            content = attributes.get("content", "").strip()
            if key and content and key not in self.page.meta:
                self.page.meta[key] = content
        elif tag == "link" and "canonical" in attributes.get("rel", "").lower().split():
            self.page.canonical = attributes.get("href", "").strip()
        elif tag in _HEADING_TAGS:
            self._capture = tag
            self._buffer = []
        elif tag == "img":
            self.page.images.append(
                {
                    "src": attributes.get("src", "").strip(),
                    "alt": attributes.get("alt", "").strip(),
                }
            )
        elif tag == "a":
            self._current_link = {
                "href": attributes.get("href", "").strip(),
                "text": "",
                "aria_label": attributes.get("aria-label", "").strip(),
                "title": attributes.get("title", "").strip(),
            }

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in _IGNORED_TEXT_TAGS and self._ignored_depth:
            self._ignored_depth -= 1

        if self._capture == tag:
            text = _clean_text(" ".join(self._buffer))
            if tag == "title":
                self.page.title = text
            elif tag in _HEADING_TAGS:
                self.page.headings.append({"level": int(tag[1]), "text": text})
            self._capture = None
            self._buffer = []

        if tag == "a" and self._current_link is not None:
            self._current_link["text"] = _clean_text(self._current_link["text"])
            self.page.links.append(self._current_link)
            self._current_link = None

    def handle_data(self, data: str) -> None:
        if self._capture:
            self._buffer.append(data)
        if self._current_link is not None:
            self._current_link["text"] += f" {data}"
        if not self._ignored_depth and data.strip():
            self._text_parts.append(data)

    def finish(self) -> None:
        """Finalize derived values after parsing."""
        text = _clean_text(" ".join(self._text_parts))
        self.page.text_word_count = len(re.findall(r"\b[\w'-]+\b", text, flags=re.UNICODE))


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def parse_html(
    html: str,
    *,
    source: str,
    source_type: Literal["url", "file"],
    page_size_bytes: int | None = None,
    final_url: str | None = None,
    status_code: int | None = None,
    response_time_ms: float | None = None,
    content_type: str | None = None,
) -> PageData:
    """Parse HTML into a :class:`PageData` object."""
    page = PageData(
        source=source,
        source_type=source_type,
        final_url=final_url,
        status_code=status_code,
        response_time_ms=response_time_ms,
        content_type=content_type,
        page_size_bytes=page_size_bytes if page_size_bytes is not None else len(html.encode("utf-8")),
    )
    parser = _PageParser(page)
    parser.feed(html)
    parser.close()
    parser.finish()
    return page
