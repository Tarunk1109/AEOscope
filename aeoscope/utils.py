"""
utils.py — Shared utilities for AEOscope.

Logging setup, URL validation, and other helpers used across modules.
"""

import logging
import re
import sys
from urllib.parse import urlparse


def setup_logging(verbose: bool = False) -> None:
    """
    Configure logging for the AEOscope CLI.

    Args:
        verbose: If True, show DEBUG level logs. Otherwise INFO+.
    """
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(levelname)s: %(message)s",
        stream=sys.stderr,
    )
    # Quiet noisy third-party libraries
    logging.getLogger("urllib3").setLevel(logging.ERROR)
    logging.getLogger("requests").setLevel(logging.ERROR)


def validate_url(url: str) -> str:
    """
    Validate and normalize a URL.

    - Adds https:// scheme if missing
    - Validates that the URL has a valid hostname

    Args:
        url: Raw URL string from CLI input.

    Returns:
        Normalized URL string.

    Raises:
        ValueError: If the URL is malformed.
    """
    url = url.strip()

    # Add scheme if missing
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)
    if not parsed.netloc:
        raise ValueError(
            f"Invalid URL: '{url}'. Please provide a valid website URL, "
            "e.g., https://example.com"
        )

    # Basic domain validation
    if not re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", parsed.netloc.split(":")[0]):
        raise ValueError(f"Invalid domain in URL: '{parsed.netloc}'")

    return url


def sanitize_brand_name(brand: str) -> str:
    """
    Sanitize brand name for use in filenames.

    Args:
        brand: Raw brand name string.

    Returns:
        URL/filename-safe slug.
    """
    # Lowercase, replace spaces/special chars with underscores
    slug = re.sub(r"[^\w\s-]", "", brand.lower())
    slug = re.sub(r"[\s-]+", "_", slug)
    return slug.strip("_")


def format_url_for_display(url: str, max_length: int = 60) -> str:
    """
    Format URL for display by stripping scheme and truncating if needed.

    Args:
        url: Full URL string.
        max_length: Maximum display length.

    Returns:
        Display-friendly URL string.
    """
    display = url.replace("https://", "").replace("http://", "")
    if len(display) > max_length:
        display = display[:max_length - 3] + "..."
    return display
