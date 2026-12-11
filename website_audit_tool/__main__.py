"""Allow running the package with ``python -m website_audit_tool``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
