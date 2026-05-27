"""
seo_analyzer.py — Traditional SEO analysis.

Applies rule-based checks to scraped data and produces structured findings
with status labels, messages, and recommendations.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Status constants
GOOD = "good"
WARNING = "warning"
BAD = "bad"


def _finding(check_id: str, label: str, status: str, message: str,
             value=None, weight: int = 10) -> dict:
    """Helper to create a standardized finding dict."""
    return {
        "id": check_id,
        "label": label,
        "status": status,
        "message": message,
        "value": value,
        "weight": weight,
    }


def analyze_title(title: Optional[str]) -> dict:
    """
    Check page title: presence and optimal length (30–60 chars).

    Returns finding dict with status 'good', 'warning', or 'bad'.
    """
    if not title:
        return _finding(
            "title", "Page Title", BAD,
            "No title tag found. This is a critical SEO issue.", None, 15
        )

    length = len(title)
    if 30 <= length <= 60:
        return _finding(
            "title", "Page Title", GOOD,
            f"Title present and well-sized ({length} chars): '{title}'",
            title, 15
        )
    elif length < 30:
        return _finding(
            "title", "Page Title", WARNING,
            f"Title is short ({length} chars, ideal 30–60): '{title}'",
            title, 15
        )
    else:
        return _finding(
            "title", "Page Title", WARNING,
            f"Title is long ({length} chars, ideal 30–60): '{title[:60]}...'",
            title, 15
        )


def analyze_meta_description(desc: Optional[str]) -> dict:
    """
    Check meta description: presence and optimal length (120–160 chars).
    """
    if not desc:
        return _finding(
            "meta_desc", "Meta Description", BAD,
            "No meta description found. Missed opportunity for click-through and AI snippet.",
            None, 15
        )

    length = len(desc)
    if 120 <= length <= 160:
        return _finding(
            "meta_desc", "Meta Description", GOOD,
            f"Meta description present and well-sized ({length} chars).",
            desc, 15
        )
    elif length < 120:
        return _finding(
            "meta_desc", "Meta Description", WARNING,
            f"Meta description is short ({length} chars, ideal 120–160). Expand it.",
            desc, 15
        )
    else:
        return _finding(
            "meta_desc", "Meta Description", WARNING,
            f"Meta description is long ({length} chars, ideal 120–160). It will be truncated.",
            desc, 15
        )


def analyze_heading_hierarchy(headings: dict) -> dict:
    """
    Check heading structure: single H1, no skipped levels.
    """
    counts = headings.get("counts", {})
    h1_count = counts.get("h1", 0)
    h1_texts = headings.get("h1", [])

    if h1_count == 0:
        return _finding(
            "headings", "Heading Hierarchy", BAD,
            "No H1 tag found. Every page should have exactly one H1.",
            counts, 15
        )
    elif h1_count > 1:
        return _finding(
            "headings", "Heading Hierarchy", WARNING,
            f"Multiple H1 tags detected ({h1_count}). Use exactly one H1 per page.",
            {"h1_texts": h1_texts, "counts": counts}, 15
        )

    # Check for skipped levels: H1 then H3 without H2
    issues = []
    prev_level = 1
    for level in range(2, 7):
        if counts.get(f"h{level}", 0) > 0:
            if level > prev_level + 1:
                issues.append(f"H{prev_level} → H{level} (skipped H{prev_level + 1})")
            prev_level = level

    if issues:
        return _finding(
            "headings", "Heading Hierarchy", WARNING,
            f"Skipped heading levels detected: {', '.join(issues)}. "
            "This disrupts content hierarchy for both SEO and AI parsing.",
            counts, 15
        )

    h1_preview = h1_texts[0] if h1_texts else ""
    return _finding(
        "headings", "Heading Hierarchy", GOOD,
        f"Single H1 found with proper hierarchy: '{h1_preview}'",
        counts, 15
    )


def analyze_image_alt(images: dict) -> dict:
    """
    Check image alt-text coverage. Target: > 80%.
    """
    total = images.get("total", 0)
    coverage = images.get("alt_coverage_pct", 100.0)

    if total == 0:
        return _finding(
            "image_alt", "Image Alt Text", GOOD,
            "No images found on this page.",
            images, 10
        )

    if coverage >= 80:
        return _finding(
            "image_alt", "Image Alt Text", GOOD,
            f"Good alt-text coverage: {coverage}% ({images['with_alt']}/{total} images).",
            images, 10
        )
    elif coverage >= 50:
        return _finding(
            "image_alt", "Image Alt Text", WARNING,
            f"Partial alt-text coverage: {coverage}% ({images['without_alt']} images missing alt text).",
            images, 10
        )
    else:
        return _finding(
            "image_alt", "Image Alt Text", BAD,
            f"Poor alt-text coverage: only {coverage}% ({images['without_alt']} images missing alt text).",
            images, 10
        )


def analyze_internal_linking(links: dict) -> dict:
    """
    Check internal linking health: at least 3 internal links, good ratio.
    """
    internal_count = links.get("internal_count", 0)
    external_count = links.get("external_count", 0)
    total = internal_count + external_count

    if internal_count >= 10:
        return _finding(
            "internal_links", "Internal Linking", GOOD,
            f"Healthy internal linking: {internal_count} internal links found.",
            links, 15
        )
    elif internal_count >= 3:
        return _finding(
            "internal_links", "Internal Linking", WARNING,
            f"Limited internal linking: {internal_count} internal links. "
            "Aim for 10+ to help crawlers and users navigate.",
            links, 15
        )
    else:
        return _finding(
            "internal_links", "Internal Linking", BAD,
            f"Very few internal links: only {internal_count} found. "
            "This hurts both SEO authority flow and AI crawl coverage.",
            links, 15
        )


def analyze_canonical(meta: dict) -> dict:
    """
    Check for canonical tag presence.
    """
    canonical = meta.get("canonical")
    if canonical:
        return _finding(
            "canonical", "Canonical Tag", GOOD,
            f"Canonical tag present: {canonical}",
            canonical, 5
        )
    return _finding(
        "canonical", "Canonical Tag", WARNING,
        "No canonical tag found. Add one to prevent duplicate content issues.",
        None, 5
    )


def analyze_open_graph(meta: dict) -> dict:
    """
    Check for Open Graph tags: og:title, og:description, og:image.
    OG tags matter for social sharing AND how AI systems parse page metadata.
    """
    og = meta.get("og", {})
    present = [k for k in ["title", "description", "image"] if og.get(k)]
    missing = [k for k in ["title", "description", "image"] if not og.get(k)]

    if len(present) == 3:
        return _finding(
            "open_graph", "Open Graph Tags", GOOD,
            "All key OG tags present: og:title, og:description, og:image.",
            og, 10
        )
    elif len(present) > 0:
        return _finding(
            "open_graph", "Open Graph Tags", WARNING,
            f"Partial OG tags: {', '.join(f'og:{p}' for p in present)} present. "
            f"Missing: {', '.join(f'og:{m}' for m in missing)}.",
            og, 10
        )
    else:
        return _finding(
            "open_graph", "Open Graph Tags", BAD,
            "No Open Graph tags found. Add og:title, og:description, og:image for "
            "better social sharing and AI metadata parsing.",
            og, 10
        )


def analyze_schema_presence(schema_list: list) -> dict:
    """
    Check whether any schema markup (JSON-LD) is present.
    Schema is the single best signal for AI understanding of content.
    """
    if not schema_list:
        return _finding(
            "schema", "Schema Markup", BAD,
            "No JSON-LD schema markup found. Schema is critical for AI engines to "
            "understand your content accurately.",
            [], 15
        )

    schema_types = []
    for schema in schema_list:
        t = schema.get("@type", "Unknown")
        if isinstance(t, list):
            schema_types.extend(t)
        else:
            schema_types.append(str(t))

    return _finding(
        "schema", "Schema Markup", GOOD,
        f"Schema markup found: {', '.join(schema_types)}.",
        schema_types, 15
    )


def run_seo_analysis(scrape_data: dict) -> dict:
    """
    Orchestrator. Runs all SEO checks and returns aggregated results.

    Args:
        scrape_data: Output from scraper.scrape_site().

    Returns:
        {
            'findings': [list of finding dicts],
            'score': int (0-100),
            'recommendations': [list of recommendation strings]
        }
    """
    meta = scrape_data.get("meta", {})
    headings = scrape_data.get("headings", {})
    images = scrape_data.get("images", {})
    links = scrape_data.get("links", {})
    schema = scrape_data.get("schema", [])

    findings = [
        analyze_title(meta.get("title")),
        analyze_meta_description(meta.get("description")),
        analyze_heading_hierarchy(headings),
        analyze_image_alt(images),
        analyze_canonical(meta),
        analyze_open_graph(meta),
        analyze_internal_linking(links),
        analyze_schema_presence(schema),
    ]

    # Calculate score
    total_weight = sum(f["weight"] for f in findings)
    earned = 0
    for f in findings:
        if f["status"] == GOOD:
            earned += f["weight"]
        elif f["status"] == WARNING:
            earned += f["weight"] * 0.5

    score = int(round(earned / total_weight * 100)) if total_weight > 0 else 0

    # Generate recommendations for non-good findings
    recommendations = _generate_seo_recommendations(findings)

    return {
        "findings": findings,
        "score": score,
        "recommendations": recommendations,
    }


def _generate_seo_recommendations(findings: list) -> list:
    """Map SEO findings to actionable recommendation strings."""
    rec_map = {
        "title": {
            BAD: ("HIGH", "Add a descriptive title tag (30–60 chars) that includes your primary keyword and brand name."),
            WARNING: ("MED", "Optimize your title tag length to 30–60 characters for best SEO performance."),
        },
        "meta_desc": {
            BAD: ("HIGH", "Write a compelling meta description (120–160 chars) that summarizes the page and entices clicks."),
            WARNING: ("MED", "Adjust your meta description to 120–160 characters for optimal display in search results."),
        },
        "headings": {
            BAD: ("HIGH", "Add a single, descriptive H1 tag that clearly states the page's main topic."),
            WARNING: ("MED", "Fix heading hierarchy: use only one H1 and ensure no heading levels are skipped."),
        },
        "image_alt": {
            BAD: ("HIGH", "Add descriptive alt text to all images — required for accessibility and SEO."),
            WARNING: ("MED", "Add alt text to the remaining images for full accessibility and SEO coverage."),
        },
        "canonical": {
            WARNING: ("LOW", "Add a canonical tag (<link rel='canonical'>) to prevent duplicate content issues."),
            BAD: ("LOW", "Add a canonical tag to establish the authoritative URL for this page."),
        },
        "open_graph": {
            BAD: ("MED", "Add Open Graph tags (og:title, og:description, og:image) for better social sharing and AI metadata."),
            WARNING: ("LOW", "Complete Open Graph tags — add the missing og: properties."),
        },
        "internal_links": {
            BAD: ("HIGH", "Increase internal linking — add at least 10 links to other key pages to improve crawlability."),
            WARNING: ("MED", "Add more internal links to other sections of your site to improve structure and navigation."),
        },
        "schema": {
            BAD: ("HIGH", "Add JSON-LD schema markup (Organization, LocalBusiness, or Article) — "
                  "this is the single most impactful change for AI engine visibility."),
        },
    }

    recommendations = []
    for finding in findings:
        if finding["status"] in (WARNING, BAD):
            fid = finding["id"]
            status = finding["status"]
            if fid in rec_map and status in rec_map[fid]:
                priority, rec = rec_map[fid][status]
                recommendations.append({"priority": priority, "text": rec})

    # Sort by priority: HIGH → MED → LOW
    priority_order = {"HIGH": 0, "MED": 1, "LOW": 2}
    recommendations.sort(key=lambda x: priority_order.get(x["priority"], 3))
    return recommendations
