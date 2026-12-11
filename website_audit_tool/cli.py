"""Command-line interface for the website audit tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .checks import audit_page
from .fetch import DEFAULT_USER_AGENT, AuditInputError, load_page
from .report import render_json, render_markdown, write_reports


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="website-audit",
        description="Audit one public URL or local HTML file for basic SEO, accessibility, and performance signals.",
        epilog="Examples:\n  website-audit examples/sample.html --output-dir examples/output\n"
        "  website-audit https://example.com --timeout 8",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("target", help="Public HTTP(S) URL or local HTML file")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Write audit.json and audit.md to this directory",
    )
    parser.add_argument(
        "--format",
        choices=["summary", "json", "markdown"],
        default="summary",
        help="Console output format when --output-dir is not used (default: summary)",
    )
    parser.add_argument("--timeout", type=float, default=10.0, help="URL fetch timeout in seconds (default: 10)")
    parser.add_argument("--user-agent", default=DEFAULT_USER_AGENT, help="User-Agent header for URL audits")
    parser.add_argument(
        "--fail-under",
        type=int,
        metavar="SCORE",
        help="Exit with status 1 when the overall score is below SCORE",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.fail_under is not None and not 0 <= args.fail_under <= 100:
        parser.error("--fail-under must be between 0 and 100")

    try:
        page = load_page(args.target, timeout=args.timeout, user_agent=args.user_agent)
    except AuditInputError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    result = audit_page(page)

    if args.output_dir:
        try:
            json_path, markdown_path = write_reports(result, args.output_dir)
        except OSError as exc:
            print(f"Error: could not write reports: {exc}", file=sys.stderr)
            return 2
        print(f"Score: {result.score}/100")
        print(f"JSON report: {json_path}")
        print(f"Markdown report: {markdown_path}")
    elif args.format == "json":
        print(render_json(result), end="")
    elif args.format == "markdown":
        print(render_markdown(result), end="")
    else:
        print(f"Source: {result.page.source}")
        print(f"Score: {result.score}/100")
        for category, score in result.category_scores.items():
            print(f"- {category}: {score}/100")
        if result.recommendations:
            print("Top recommendations:")
            for item in result.recommendations[:5]:
                print(f"- [{item['priority']}] {item['recommendation']}")

    if args.fail_under is not None and result.score < args.fail_under:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
