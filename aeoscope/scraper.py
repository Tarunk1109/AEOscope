"""
scraper.py — Fetches and parses HTML, extracts all signals needed for analysis.

This module is the foundation of AEOscope. It fetches a URL, parses the HTML
using BeautifulSoup, and extracts every signal used by the SEO and AEO analyzers.
"""

import json
import logging
import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

USER_AGENT = "AEOscope/1.0 (+research-tool)"
DEFAULT_TIMEOUT = 10


def fetch_url(url: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    """
    Fetch HTML content from a URL.

    Handles redirects, sets a polite User-Agent, and raises on 4xx/5xx responses.

    Args:
        url: The URL to fetch.
        timeout: Request timeout in seconds.

    Returns:
        Raw HTML string.

    Raises:
        requests.HTTPError: On 4xx/5xx responses.
        requests.RequestException: On connection/timeout errors.
    """
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    try:
        response = requests.get(
            url, headers=headers, timeout=timeout, allow_redirects=True
        )
        response.raise_for_status()
        return response.text
    except requests.Timeout:
        raise requests.RequestException(
            f"Request timed out after {timeout}s for: {url}"
        )
    except requests.ConnectionError:
        raise requests.RequestException(
            f"Could not connect to: {url}. Check the URL and your internet connection."
        )


def parse_html(html: str) -> BeautifulSoup:
    """
    Return a parsed BeautifulSoup object using lxml parser.

    Args:
        html: Raw HTML string.

    Returns:
        Parsed BeautifulSoup object.
    """
    return BeautifulSoup(html, "lxml")


def extract_meta_tags(soup: BeautifulSoup) -> dict:
    """
    Extract all meta tag information including OG and Twitter tags.

    Returns:
        {
            'title': str | None,
            'description': str | None,
            'keywords': str | None,
            'canonical': str | None,
            'robots': str | None,
            'og': {'title': str, 'description': str, 'image': str, ...},
            'twitter': {'title': str, 'description': str, ...}
        }
    """
    result = {
        "title": None,
        "description": None,
        "keywords": None,
        "canonical": None,
        "robots": None,
        "og": {},
        "twitter": {},
    }

    # Page title
    title_tag = soup.find("title")
    if title_tag:
        result["title"] = title_tag.get_text(strip=True)

    # Standard meta tags
    for meta in soup.find_all("meta"):
        name = (meta.get("name") or "").lower()
        prop = (meta.get("property") or "").lower()
        content = meta.get("content", "")

        if name == "description":
            result["description"] = content
        elif name == "keywords":
            result["keywords"] = content
        elif name == "robots":
            result["robots"] = content
        elif prop.startswith("og:"):
            key = prop[3:]  # strip "og:"
            result["og"][key] = content
        elif name.startswith("twitter:"):
            key = name[8:]  # strip "twitter:"
            result["twitter"][key] = content
        elif prop.startswith("twitter:"):
            key = prop[8:]
            result["twitter"][key] = content

    # Canonical tag
    canonical = soup.find("link", {"rel": "canonical"})
    if canonical:
        result["canonical"] = canonical.get("href")

    return result


def extract_headings(soup: BeautifulSoup) -> dict:
    """
    Extract all heading tags (H1–H6) and their text content.

    Returns:
        {
            'h1': [list of h1 texts],
            'h2': [...],
            ...,
            'h6': [...],
            'counts': {'h1': 1, 'h2': 4, ...}
        }
    """
    result = {f"h{i}": [] for i in range(1, 7)}
    result["counts"] = {f"h{i}": 0 for i in range(1, 7)}

    for level in range(1, 7):
        tag = f"h{level}"
        tags = soup.find_all(tag)
        result[tag] = [h.get_text(strip=True) for h in tags]
        result["counts"][tag] = len(tags)

    return result


def extract_schema_markup(soup: BeautifulSoup) -> list:
    """
    Parse all <script type='application/ld+json'> blocks.

    Returns:
        List of parsed JSON-LD objects (dicts). Invalid JSON blocks are skipped.
    """
    schemas = []
    for script in soup.find_all("script", {"type": "application/ld+json"}):
        try:
            data = json.loads(script.string or "")
            # Handle both single objects and arrays
            if isinstance(data, list):
                schemas.extend(data)
            elif isinstance(data, dict):
                schemas.append(data)
        except (json.JSONDecodeError, TypeError) as e:
            logger.debug(f"Skipping invalid JSON-LD block: {e}")
    return schemas


def extract_main_content(soup: BeautifulSoup) -> str:
    """
    Extract the main readable text content from the page.

    Strips navigation, footer, scripts, styles, and other non-content elements.
    Used as the primary input for Claude API analysis.

    Returns:
        Clean text string of main page content.
    """
    # Remove noise elements
    for tag in soup.find_all(
        ["nav", "footer", "header", "script", "style", "noscript", "aside",
         "form", "iframe", "button", "input", "select", "textarea"]
    ):
        tag.decompose()

    # Try to find main content area first
    main = soup.find("main") or soup.find(attrs={"id": "main"}) or \
           soup.find(attrs={"id": "content"}) or soup.find(attrs={"role": "main"})

    if main:
        text = main.get_text(separator="\n", strip=True)
    else:
        body = soup.find("body")
        text = body.get_text(separator="\n", strip=True) if body else ""

    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_links(soup: BeautifulSoup, base_url: str) -> dict:
    """
    Categorize all hyperlinks as internal or external.

    Args:
        soup: Parsed BeautifulSoup object.
        base_url: The base URL of the page being analyzed.

    Returns:
        {
            'internal': [list of internal URLs],
            'external': [list of external URLs],
            'internal_count': int,
            'external_count': int
        }
    """
    base_domain = urlparse(base_url).netloc.lower().lstrip("www.")
    internal = []
    external = []

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()

        # Skip anchors, javascript, mailto, tel
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue

        # Resolve relative URLs
        full_url = urljoin(base_url, href)
        parsed = urlparse(full_url)

        if not parsed.scheme in ("http", "https"):
            continue

        link_domain = parsed.netloc.lower().lstrip("www.")

        if link_domain == base_domain or link_domain.endswith(f".{base_domain}"):
            internal.append(full_url)
        else:
            external.append(full_url)

    # Deduplicate
    internal = list(dict.fromkeys(internal))
    external = list(dict.fromkeys(external))

    return {
        "internal": internal,
        "external": external,
        "internal_count": len(internal),
        "external_count": len(external),
    }


def extract_images(soup: BeautifulSoup) -> dict:
    """
    Analyze image alt-text coverage.

    Returns:
        {
            'total': int,
            'with_alt': int,
            'without_alt': int,
            'alt_coverage_pct': float
        }
    """
    images = soup.find_all("img")
    total = len(images)
    with_alt = sum(
        1 for img in images
        if img.get("alt") is not None and img.get("alt", "").strip() != ""
    )
    without_alt = total - with_alt
    coverage = (with_alt / total * 100) if total > 0 else 100.0

    return {
        "total": total,
        "with_alt": with_alt,
        "without_alt": without_alt,
        "alt_coverage_pct": round(coverage, 1),
    }


def scrape_site(url: str) -> dict:
    """
    Orchestrator function. Fetches a URL and runs all extractors.

    Args:
        url: The website URL to scrape.

    Returns:
        Full scrape payload dict combining all extracted signals.

    Raises:
        requests.RequestException: If the URL cannot be fetched.
    """
    logger.info(f"Fetching: {url}")
    html = fetch_url(url)

    logger.info("Parsing HTML...")
    soup = parse_html(html)

    return {
        "url": url,
        "html_length": len(html),
        "meta": extract_meta_tags(soup),
        "headings": extract_headings(soup),
        "schema": extract_schema_markup(soup),
        "main_content": extract_main_content(soup),
        "links": extract_links(soup, url),
        "images": extract_images(soup),
        # Internal use only: raw HTML for AEO soup-based analysis
        # Not included in JSON export (too large)
        "_raw_html": html,
    }
