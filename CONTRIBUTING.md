# Contributing

Thanks for considering a contribution.

## Development setup

The project uses only the Python standard library and requires Python 3.10 or newer.

```bash
git clone <repository-url>
cd website-audit-tool
python3 -m unittest discover -s tests -v
```

## Making changes

1. Keep the tool single-page by default; do not add crawling without explicit limits and safeguards.
2. Add or update tests for every scoring or parsing change.
3. Prefer clear check messages and actionable recommendations over opaque scores.
4. Document new checks, limitations, and security implications in the README.
5. Run compilation and tests before opening a pull request:

```bash
python3 -m compileall -q website_audit_tool tests
python3 -m unittest discover -s tests -v
python3 -m website_audit_tool examples/sample.html --output-dir examples/output
```

## Pull requests

Explain the user problem, the behavior change, and how it was tested. Avoid adding third-party dependencies unless they provide substantial value and are discussed first.
