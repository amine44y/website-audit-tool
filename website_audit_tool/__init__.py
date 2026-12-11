"""Website Audit Tool: single-page SEO and accessibility checks."""

from .checks import audit_page
from .fetch import load_page
from .models import AuditResult, Check, PageData
from .parser import parse_html

__version__ = "1.0.0"
__all__ = ["AuditResult", "Check", "PageData", "__version__", "audit_page", "load_page", "parse_html"]
