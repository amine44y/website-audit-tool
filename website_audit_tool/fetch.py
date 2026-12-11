"""Single-page loading for URLs and local HTML files."""

from __future__ import annotations

import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from .models import PageData
from .parser import parse_html

DEFAULT_USER_AGENT = "WebsiteAuditTool/1.0 (+single-page audit; respects timeouts)"
MAX_PAGE_BYTES = 10 * 1024 * 1024


class AuditInputError(ValueError):
    """Raised when the requested page cannot be loaded safely."""


def is_url(value: str) -> bool:
    """Return True when *value* is an HTTP(S) URL."""
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def load_page(target: str, *, timeout: float = 10.0, user_agent: str = DEFAULT_USER_AGENT) -> PageData:
    """Load one public URL or local HTML file without crawling."""
    if timeout <= 0:
        raise AuditInputError("Timeout must be greater than zero.")
    if is_url(target):
        return _load_url(target, timeout=timeout, user_agent=user_agent)
    return _load_file(Path(target).expanduser())


def _load_file(path: Path) -> PageData:
    if not path.exists():
        raise AuditInputError(f"File not found: {path}")
    if not path.is_file():
        raise AuditInputError(f"Not a file: {path}")
    if path.stat().st_size > MAX_PAGE_BYTES:
        raise AuditInputError(f"File is larger than the {MAX_PAGE_BYTES // (1024 * 1024)} MB safety limit.")

    raw = path.read_bytes()
    html = raw.decode("utf-8", errors="replace")
    return parse_html(
        html,
        source=str(path),
        source_type="file",
        page_size_bytes=len(raw),
        content_type="text/html",
    )


def _load_url(url: str, *, timeout: float, user_agent: str) -> PageData:
    request = Request(
        url,
        headers={
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1",
        },
        method="GET",
    )
    started = time.perf_counter()
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_PAGE_BYTES + 1)
            elapsed_ms = (time.perf_counter() - started) * 1000
            if len(raw) > MAX_PAGE_BYTES:
                raise AuditInputError(
                    f"Page is larger than the {MAX_PAGE_BYTES // (1024 * 1024)} MB safety limit."
                )
            content_type = response.headers.get_content_type()
            charset = response.headers.get_content_charset() or "utf-8"
            html = raw.decode(charset, errors="replace")
            return parse_html(
                html,
                source=url,
                source_type="url",
                page_size_bytes=len(raw),
                final_url=response.geturl(),
                status_code=response.status,
                response_time_ms=round(elapsed_ms, 1),
                content_type=content_type,
            )
    except HTTPError as exc:
        raise AuditInputError(f"HTTP {exc.code} while fetching {url}: {exc.reason}") from exc
    except URLError as exc:
        raise AuditInputError(f"Could not fetch {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise AuditInputError(f"Timed out after {timeout:g} seconds while fetching {url}.") from exc
