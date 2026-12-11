# Website Audit Tool

A dependency-free Python CLI that audits **one public URL or local HTML file** for practical SEO, accessibility, content, and performance signals.

It produces a clear score, category breakdown, individual findings, and prioritized recommendations in JSON and Markdown. The tool intentionally does **not** crawl a website or execute JavaScript.

## Why this exists

Small businesses and freelancers often need a fast first-pass review before investing in a full technical SEO or accessibility audit. This project turns common page-level issues—missing metadata, weak heading structure, missing image alt text, broken in-page anchors, and slow HTML delivery—into a repeatable report.

## Features

- Audits a public HTTP(S) URL or a local HTML file
- Checks title and meta description presence and length
- Validates H1 usage and heading hierarchy
- Finds images missing alt text
- Counts links and detects empty, placeholder, and broken in-page anchor links
- Flags empty or generic link text
- Checks viewport, document language, canonical URL, Open Graph fields, and robots meta
- Measures HTML size and, for URLs, single-request fetch time
- Calculates overall and category scores
- Produces prioritized recommendations
- Writes machine-readable JSON and human-readable Markdown
- Uses only the Python standard library
- Supports timeout, custom User-Agent, and CI score thresholds

## Quick start

Requires Python 3.10 or newer.

Audit the included sample:

```bash
python3 -m website_audit_tool examples/sample.html --output-dir examples/output
```

Audit a public page:

```bash
python3 -m website_audit_tool https://example.com --timeout 8 --output-dir output
```

Print JSON to the terminal:

```bash
python3 -m website_audit_tool examples/sample.html --format json
```

Fail a CI job when the score is below a threshold:

```bash
python3 -m website_audit_tool examples/sample.html --fail-under 80
```

Install the console command locally:

```bash
python3 -m pip install .
website-audit examples/sample.html
```

## Example result

The included sample is a realistic small-store page with three intentional issues: a broken in-page anchor, one image without alt text, and a missing `og:image`.

Generated reports are available in:

- [`examples/output/audit.json`](examples/output/audit.json)
- [`examples/output/audit.md`](examples/output/audit.md)

## Checks and scoring

| Category | Checks |
|---|---|
| SEO | Title, meta description, canonical, Open Graph, robots meta |
| Accessibility | Heading hierarchy, image alt text, descriptive links, viewport, language |
| Content | Single H1, links and in-page anchors |
| Performance | HTML size and URL fetch time |

Each check has a fixed point value. The overall score is earned points divided by available points. URL audits include response time; local-file audits do not, so their maximum available points differ slightly.

## Architecture

```text
website_audit_tool/
├── __init__.py      Public API and version
├── __main__.py      python -m entry point
├── cli.py           Argument parsing, output modes, exit codes
├── fetch.py         Safe single-page URL/file loading
├── parser.py        Standard-library HTML parser
├── checks.py        Scoring rules and recommendations
├── models.py        Typed dataclasses for pages, checks, and results
└── report.py        JSON and Markdown rendering
```

The separation keeps network/file access, parsing, scoring, and presentation independently testable.

## Security and responsible use

- Only audit websites you own or have permission to test.
- The tool fetches exactly one URL and does not follow links or crawl.
- Requests use a descriptive User-Agent and a configurable timeout.
- Downloads are capped at 10 MB to avoid accidental memory exhaustion.
- It does not submit forms, authenticate, bypass access controls, or test for vulnerabilities.
- Reports may contain page titles, URLs, and metadata; review them before sharing.

## Limitations

This is a static, first-pass audit—not a replacement for browser-based tools.

- JavaScript-rendered content is not executed.
- External link destinations are not fetched or verified.
- CSS contrast, keyboard behavior, focus order, and ARIA implementation are not evaluated.
- Performance timing covers one HTML fetch from the current network, not Core Web Vitals.
- SEO length ranges are practical guidance, not ranking guarantees.
- Accessibility checks are heuristic and do not certify WCAG compliance.

## Development

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

Compile all modules:

```bash
python3 -m compileall -q website_audit_tool tests
```

GitHub Actions runs compilation, tests, and the sample audit on Python 3.10, 3.11, and 3.12.

## Roadmap

- Optional sitemap sampling with explicit page limits
- Structured-data presence checks
- Image dimension and loading-attribute checks
- HTML report export
- Configurable scoring profiles for stores, blogs, and landing pages

## License

MIT. See [`LICENSE`](LICENSE).
