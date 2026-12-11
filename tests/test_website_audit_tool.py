"""Tests for parsing, scoring, reporting, and the CLI."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from website_audit_tool import audit_page, load_page, parse_html
from website_audit_tool.cli import main
from website_audit_tool.report import render_json, render_markdown

GOOD_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Practical Kitchen Storage for Small Homes</title>
  <meta name="description" content="Discover practical kitchen storage, drawer organizers, spice racks, and compact tools designed for small homes, clear pricing, and reliable local delivery.">
  <link rel="canonical" href="https://example.com/storage">
  <meta property="og:title" content="Kitchen Storage">
  <meta property="og:description" content="Practical organizers for small homes.">
  <meta property="og:type" content="website">
  <meta property="og:image" content="https://example.com/storage.jpg">
</head>
<body>
  <h1>Kitchen storage that works</h1>
  <h2>Featured products</h2>
  <img src="organizer.jpg" alt="Drawer organizer holding kitchen utensils">
  <a href="#products">Browse featured products</a>
  <section id="products"><p>Useful products.</p></section>
</body>
</html>
"""

WEAK_HTML = """<!doctype html>
<html>
<head><title>Hi</title><meta name="robots" content="noindex,nofollow"></head>
<body>
  <h2>Welcome</h2>
  <h4>Skipped heading</h4>
  <img src="hero.jpg">
  <a href="#">click here</a>
  <a href="#nowhere">Missing section</a>
</body>
</html>
"""


class WebsiteAuditToolTests(unittest.TestCase):
    def test_good_page_scores_high(self) -> None:
        result = audit_page(parse_html(GOOD_HTML, source="good.html", source_type="file"))
        self.assertGreaterEqual(result.score, 95)
        self.assertEqual(result.page.title, "Practical Kitchen Storage for Small Homes")
        self.assertEqual(result.recommendations, [])

    def test_weak_page_reports_prioritized_issues(self) -> None:
        result = audit_page(parse_html(WEAK_HTML, source="weak.html", source_type="file"))
        failed = {check.id for check in result.checks if check.status == "fail"}
        self.assertIn("meta_description", failed)
        self.assertIn("h1", failed)
        self.assertIn("image_alt", failed)
        self.assertIn("language", failed)
        self.assertLess(result.score, 50)
        self.assertTrue(result.recommendations)
        self.assertEqual(result.recommendations[0]["priority"], "high")

    def test_broken_anchor_and_generic_link_text_are_detected(self) -> None:
        result = audit_page(parse_html(WEAK_HTML, source="weak.html", source_type="file"))
        checks = {check.id: check for check in result.checks}
        self.assertIn("broken anchors", checks["links"].message)
        self.assertIn("generic text", checks["link_text"].message)

    def test_reports_are_rendered(self) -> None:
        result = audit_page(parse_html(GOOD_HTML, source="good.html", source_type="file"))
        payload = json.loads(render_json(result))
        markdown = render_markdown(result)
        self.assertEqual(payload["score"], result.score)
        self.assertIn("# Website Audit Report", markdown)
        self.assertIn("Category scores", markdown)

    def test_cli_writes_reports_for_local_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "index.html"
            page.write_text(GOOD_HTML, encoding="utf-8")
            output = root / "output"
            exit_code = main([str(page), "--output-dir", str(output)])
            self.assertEqual(exit_code, 0)
            self.assertTrue((output / "audit.json").exists())
            self.assertTrue((output / "audit.md").exists())
            loaded = load_page(str(page))
            self.assertEqual(loaded.source_type, "file")


if __name__ == "__main__":
    unittest.main()
