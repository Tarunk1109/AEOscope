"""
aeo_analyzer.py — Answer Engine Optimization (AEO) analysis.

Checks signals specifically relevant to how AI engines (ChatGPT, Gemini,
Perplexity, Claude) understand, parse, and cite web content. These signals
go beyond traditional SEO and target the new AI search paradigm.
"""

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Optional

from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Status constants
GOOD = "good"
WARNING = "warning"
BAD = "bad"

# AEO-specific schema types that directly improve AI understanding
AEO_SCHEMA_TYPES = {
    "FAQPage", "QAPage", "HowTo", "Article", "NewsArticle", "BlogPosting",
    "Person", "Organization", "LocalBusiness", "Product", "Review",
    "BreadcrumbList", "WebPage", "AboutPage"
}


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


def detect_qa_structure(soup: BeautifulSoup, content: str) -> dict:
    """
    Detect Q&A patterns in page content.

    Looks for:
    - Sentences/elements ending in '?' followed by answers
    - FAQ accordion patterns (dt/dd, details/summary)
    - Heading-style questions (H2/H3 ending in ?)
    - Definition-list patterns

    Returns finding dict.
    """
    qa_count = 0
    examples = []

    # Pattern 1: Heading tags ending in '?'
    for level in range(1, 7):
        for heading in soup.find_all(f"h{level}"):
            text = heading.get_text(strip=True)
            if text.endswith("?") and len(text) > 10:
                qa_count += 1
                if len(examples) < 3:
                    examples.append(text)

    # Pattern 2: FAQ schema accordion patterns (details/summary, dt/dd)
    for summary in soup.find_all("summary"):
        text = summary.get_text(strip=True)
        if text.endswith("?") or len(text) > 10:
            qa_count += 1
            if len(examples) < 3:
                examples.append(text)

    for dt in soup.find_all("dt"):
        text = dt.get_text(strip=True)
        if text.endswith("?"):
            qa_count += 1
            if len(examples) < 3:
                examples.append(text)

    # Pattern 3: Paragraph/text containing question sentences
    question_pattern = re.compile(
        r'(?:^|\n)((?:What|How|Why|When|Where|Who|Which|Can|Does|Is|Are|Do|Will|Should|Could)\s[^?\n]{10,80}\?)',
        re.MULTILINE | re.IGNORECASE
    )
    text_questions = question_pattern.findall(content)
    qa_count += len(text_questions)
    for q in text_questions[:3]:
        if q not in examples:
            examples.append(q.strip())

    value = {"qa_count": qa_count, "examples": examples[:5]}

    if qa_count >= 5:
        return _finding(
            "qa_structure", "Q&A Content Structure", GOOD,
            f"Strong Q&A structure detected: {qa_count} questions/answers found. "
            "AI engines love clearly structured Q&A content.",
            value, 15
        )
    elif qa_count >= 1:
        return _finding(
            "qa_structure", "Q&A Content Structure", WARNING,
            f"Some Q&A structure detected ({qa_count} found), but more would help. "
            "Aim for a dedicated FAQ section with 5+ questions.",
            value, 15
        )
    else:
        return _finding(
            "qa_structure", "Q&A Content Structure", BAD,
            "No Q&A structure detected. AI engines strongly favor content that "
            "directly answers questions. Add a FAQ section.",
            value, 15
        )


def check_faq_schema(schema_list: list) -> dict:
    """
    Look for AEO-relevant schema types in JSON-LD: FAQPage, QAPage, HowTo, Article.
    These schema types directly improve how AI search engines parse your content.
    """
    found_types = []
    for schema in schema_list:
        schema_type = schema.get("@type", "")
        if isinstance(schema_type, list):
            for t in schema_type:
                if t in AEO_SCHEMA_TYPES:
                    found_types.append(t)
        elif schema_type in AEO_SCHEMA_TYPES:
            found_types.append(schema_type)

    # Priority types: FAQPage, QAPage, HowTo get highest marks
    high_value_types = {"FAQPage", "QAPage", "HowTo", "Article", "NewsArticle", "BlogPosting"}
    high_found = [t for t in found_types if t in high_value_types]

    if high_found:
        return _finding(
            "faq_schema", "AEO Schema (FAQPage/Article/HowTo)", GOOD,
            f"High-value AEO schema found: {', '.join(high_found)}. "
            "This is excellent for AI engine content extraction.",
            found_types, 15
        )
    elif found_types:
        return _finding(
            "faq_schema", "AEO Schema (FAQPage/Article/HowTo)", WARNING,
            f"Some schema found ({', '.join(found_types)}) but no FAQ/Article/HowTo type. "
            "Add FAQPage schema for maximum AI visibility.",
            found_types, 15
        )
    else:
        return _finding(
            "faq_schema", "AEO Schema (FAQPage/Article/HowTo)", BAD,
            "No AEO-relevant schema found. Adding FAQPage, Article, or HowTo JSON-LD "
            "markup dramatically improves AI engine understanding.",
            [], 15
        )


def analyze_authority_signals(soup: BeautifulSoup, content: str) -> dict:
    """
    Check for E-E-A-T signals (Experience, Expertise, Authoritativeness, Trust):
    - Author bylines
    - Publish/update dates
    - About page links
    - Citations/external references
    - Contact info

    These signals help AI engines assess the credibility of content.
    """
    signals_found = []
    signals_missing = []

    # Author byline
    author_patterns = [
        soup.find(attrs={"class": re.compile(r"author|byline", re.I)}),
        soup.find("span", {"itemprop": "author"}),
        soup.find("a", {"rel": "author"}),
        soup.find(attrs={"itemprop": "author"}),
    ]
    has_author = any(a for a in author_patterns)
    if has_author:
        signals_found.append("author byline")
    else:
        # Check content for author patterns
        if re.search(r"by\s+[A-Z][a-z]+\s+[A-Z][a-z]+|written by|author:", content, re.I):
            signals_found.append("author mention in text")
        else:
            signals_missing.append("author byline")

    # Publish/update dates
    date_patterns = [
        soup.find("time"),
        soup.find(attrs={"itemprop": re.compile(r"date", re.I)}),
        soup.find(attrs={"class": re.compile(r"date|published|updated", re.I)}),
    ]
    has_date = any(d for d in date_patterns)
    if has_date:
        signals_found.append("publish/update date")
    else:
        signals_missing.append("publish/update date")

    # About page link
    about_links = soup.find_all("a", href=re.compile(r"/about|/who-we-are|/our-story|/team", re.I))
    if about_links:
        signals_found.append("About page link")
    else:
        signals_missing.append("About page link")

    # Contact info
    contact_indicators = [
        soup.find("a", href=re.compile(r"/contact|/get-in-touch|/reach-us", re.I)),
        soup.find("a", href=re.compile(r"mailto:", re.I)),
        soup.find(attrs={"class": re.compile(r"contact|phone|email|address", re.I)}),
    ]
    has_contact = any(c for c in contact_indicators)
    if has_contact:
        signals_found.append("contact info")
    else:
        signals_missing.append("contact info")

    value = {"found": signals_found, "missing": signals_missing}
    found_count = len(signals_found)
    total = found_count + len(signals_missing)

    if found_count >= 3:
        return _finding(
            "authority", "Authority & Trust Signals", GOOD,
            f"Good E-E-A-T signals: {', '.join(signals_found)}.",
            value, 10
        )
    elif found_count >= 1:
        return _finding(
            "authority", "Authority & Trust Signals", WARNING,
            f"Partial E-E-A-T signals ({found_count}/{total}): found {', '.join(signals_found)}. "
            f"Missing: {', '.join(signals_missing)}.",
            value, 10
        )
    else:
        return _finding(
            "authority", "Authority & Trust Signals", BAD,
            "No E-E-A-T signals detected. AI engines use author info, dates, "
            "and contact details to assess content credibility.",
            value, 10
        )


def analyze_entity_clarity(content: str, brand: str) -> dict:
    """
    Assess how clearly the brand/entity is defined in the content.

    AI engines need clear entity definitions to accurately answer
    "What is [Brand]?" questions. Checks:
    - Brand name mentioned in first 100 words
    - Clear identity statement ("X is a...", "We are a...")
    - Entity disambiguation (industry, location, founding info)
    """
    signals_found = []
    signals_missing = []

    # Check first 100 words for brand mention
    words = content.split()
    first_100 = " ".join(words[:100])
    brand_lower = brand.lower()

    if brand_lower in first_100.lower():
        signals_found.append(f"'{brand}' mentioned in first 100 words")
    else:
        signals_missing.append(f"'{brand}' not mentioned in first 100 words")

    # Clear identity statement
    identity_patterns = [
        rf"{re.escape(brand)}\s+is\s+(?:a|an|the)\s+",
        r"we\s+are\s+(?:a|an|the)\s+",
        r"we\s+(?:provide|offer|specialize|help|build|create)\s+",
        rf"{re.escape(brand)}\s+(?:provides|offers|specializes|helps|builds|creates)\s+",
    ]
    has_identity = any(
        re.search(p, content, re.IGNORECASE) for p in identity_patterns
    )
    if has_identity:
        signals_found.append("clear identity statement")
    else:
        signals_missing.append("clear 'X is a...' identity statement")

    # Industry/category mention
    industry_words = [
        "company", "agency", "studio", "firm", "platform", "service", "tool",
        "software", "app", "store", "shop", "restaurant", "bakery", "clinic",
        "consulting", "startup", "business", "solutions", "technology"
    ]
    content_lower = content.lower()
    has_industry = any(word in content_lower for word in industry_words)
    if has_industry:
        signals_found.append("industry/category mentioned")
    else:
        signals_missing.append("industry/category type")

    # Location or founding year (helps disambiguation)
    location_pattern = re.compile(
        r"\b(?:based in|located in|founded in|established in|serving)\b|"
        r"\b(?:20\d{2}|19\d{2})\b",
        re.IGNORECASE
    )
    if location_pattern.search(content):
        signals_found.append("location or founding info")
    else:
        signals_missing.append("location or founding year")

    value = {"found": signals_found, "missing": signals_missing}
    found_count = len(signals_found)

    if found_count >= 3:
        return _finding(
            "entity_clarity", "Entity Clarity", GOOD,
            f"Brand entity clearly defined: {', '.join(signals_found)}.",
            value, 15
        )
    elif found_count >= 1:
        return _finding(
            "entity_clarity", "Entity Clarity", WARNING,
            f"Partial entity clarity ({found_count}/4 signals). "
            f"Missing: {', '.join(signals_missing)}.",
            value, 15
        )
    else:
        return _finding(
            "entity_clarity", "Entity Clarity", BAD,
            "Brand entity not clearly defined. An AI assistant cannot confidently "
            f"answer 'What is {brand}?' from this content alone.",
            value, 15
        )


def analyze_content_density(content: str) -> dict:
    """
    Measure content quality and quantity for AI extraction.

    Checks:
    - Word count (500+ words is good)
    - Average sentence length (shorter = more citable)
    - Presence of structured content (lists, tables)
    """
    words = content.split()
    word_count = len(words)

    # Average sentence length
    sentences = re.split(r'[.!?]+', content)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.split()) > 2]
    avg_sentence_length = (
        sum(len(s.split()) for s in sentences) / len(sentences)
        if sentences else 0
    )

    value = {
        "word_count": word_count,
        "avg_sentence_length": round(avg_sentence_length, 1),
    }

    if word_count >= 500:
        density_status = GOOD
        density_msg = f"Good content density: {word_count} words."
    elif word_count >= 200:
        density_status = WARNING
        density_msg = f"Moderate content: {word_count} words. Aim for 500+ for better AI coverage."
    else:
        density_status = BAD
        density_msg = f"Thin content: only {word_count} words. AI engines need more to extract facts."

    return _finding(
        "content_density", "Content Density", density_status,
        density_msg, value, 10
    )


def analyze_structured_content(soup: BeautifulSoup) -> dict:
    """
    Check for structured content elements (lists, tables, definition lists).
    AI engines parse and cite structured content much more readily than prose.
    """
    ul_count = len(soup.find_all("ul"))
    ol_count = len(soup.find_all("ol"))
    table_count = len(soup.find_all("table"))
    dl_count = len(soup.find_all("dl"))

    total_structured = ul_count + ol_count + table_count + dl_count
    value = {
        "unordered_lists": ul_count,
        "ordered_lists": ol_count,
        "tables": table_count,
        "definition_lists": dl_count,
    }

    if total_structured >= 5:
        return _finding(
            "structured_content", "Structured Content (Lists/Tables)", GOOD,
            f"Good use of structured content: {ul_count} lists, {table_count} tables.",
            value, 15
        )
    elif total_structured >= 2:
        return _finding(
            "structured_content", "Structured Content (Lists/Tables)", WARNING,
            f"Some structured content found ({total_structured} elements). "
            "Add more bullet lists, numbered steps, or tables to improve AI parsability.",
            value, 15
        )
    else:
        return _finding(
            "structured_content", "Structured Content (Lists/Tables)", BAD,
            "No structured content (lists, tables) detected. AI engines strongly prefer "
            "structured data over unformatted paragraphs.",
            value, 15
        )


def analyze_freshness(soup: BeautifulSoup, schema_list: list) -> dict:
    """
    Detect last-updated date from schema or visible page elements.
    Fresh content signals higher credibility to AI engines.
    """
    found_date = None
    one_year_ago = datetime.now(timezone.utc) - timedelta(days=365)

    # Check schema for dateModified / datePublished
    for schema in schema_list:
        for date_key in ("dateModified", "datePublished", "uploadDate"):
            date_val = schema.get(date_key)
            if date_val:
                found_date = date_val
                break
        if found_date:
            break

    # Check <time> tags
    if not found_date:
        time_tag = soup.find("time")
        if time_tag:
            found_date = time_tag.get("datetime") or time_tag.get_text(strip=True)

    # Check meta tags
    if not found_date:
        for meta in soup.find_all("meta"):
            name = (meta.get("name") or meta.get("property") or "").lower()
            if "modified" in name or "published" in name or "date" in name:
                found_date = meta.get("content")
                if found_date:
                    break

    if not found_date:
        return _finding(
            "freshness", "Content Freshness", WARNING,
            "No publish or last-updated date detected. Add dateModified to your "
            "schema markup to signal content freshness to AI engines.",
            None, 10
        )

    # Try to parse and assess recency
    try:
        # Handle various date formats
        date_str = str(found_date)[:10]  # Take date portion
        parsed = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        if parsed >= one_year_ago:
            return _finding(
                "freshness", "Content Freshness", GOOD,
                f"Content appears fresh — date detected: {date_str}.",
                found_date, 10
            )
        else:
            return _finding(
                "freshness", "Content Freshness", WARNING,
                f"Content may be stale — last date detected: {date_str}. "
                "Update content and dateModified schema regularly.",
                found_date, 10
            )
    except (ValueError, TypeError):
        return _finding(
            "freshness", "Content Freshness", GOOD,
            f"Date information detected: {str(found_date)[:30]}.",
            found_date, 10
        )


def analyze_about_contact_links(soup: BeautifulSoup) -> dict:
    """
    Check for About and Contact page links.
    AI engines use these to build a complete picture of the entity.
    """
    has_about = bool(soup.find("a", href=re.compile(
        r"/about|/who-we-are|/our-story|/company|/team", re.I
    )))
    has_contact = bool(soup.find("a", href=re.compile(
        r"/contact|/get-in-touch|/reach-us|/support", re.I
    )) or soup.find("a", href=re.compile(r"mailto:", re.I)))

    value = {"has_about": has_about, "has_contact": has_contact}

    if has_about and has_contact:
        return _finding(
            "about_contact", "About & Contact Pages Linked", GOOD,
            "Both About and Contact page links detected. Good for E-E-A-T signals.",
            value, 10
        )
    elif has_about or has_contact:
        missing = []
        if not has_about:
            missing.append("About page")
        if not has_contact:
            missing.append("Contact page")
        return _finding(
            "about_contact", "About & Contact Pages Linked", WARNING,
            f"Missing links to: {', '.join(missing)}. "
            "Both pages help AI understand and trust your brand.",
            value, 10
        )
    else:
        return _finding(
            "about_contact", "About & Contact Pages Linked", BAD,
            "No About or Contact page links found. These are critical for "
            "establishing brand identity and trustworthiness.",
            value, 10
        )


def run_aeo_analysis(scrape_data: dict, brand: str) -> dict:
    """
    Orchestrator. Runs all AEO checks and returns aggregated results.

    Args:
        scrape_data: Output from scraper.scrape_site().
        brand: The brand name being audited.

    Returns:
        {
            'findings': [list of finding dicts],
            'score': int (0-100),
            'recommendations': [list of recommendation dicts]
        }
    """
    from bs4 import BeautifulSoup

    # We need a soup object — re-parse from the main content isn't ideal,
    # but scrape_data contains the content and we can reconstruct.
    # For AEO, most checks use content string + schema list directly.
    content = scrape_data.get("main_content", "")
    schema_list = scrape_data.get("schema", [])

    # Re-fetch soup from the stored HTML isn't available here, so we
    # parse what we have. The scraper should ideally pass soup or raw HTML.
    # We'll create a minimal soup from content for structural checks.
    # Note: For real production, we'd pass soup through. This works for CLI.
    # Fallback: wrap content in HTML for soup-based checks
    try:
        soup = BeautifulSoup(f"<html><body>{content}</body></html>", "lxml")
    except Exception:
        soup = BeautifulSoup("", "lxml")

    # Use actual HTML if available (passed through extended scrape_data)
    if scrape_data.get("_raw_html"):
        try:
            soup = BeautifulSoup(scrape_data["_raw_html"], "lxml")
        except Exception:
            pass

    findings = [
        detect_qa_structure(soup, content),
        check_faq_schema(schema_list),
        analyze_authority_signals(soup, content),
        analyze_entity_clarity(content, brand),
        analyze_content_density(content),
        analyze_about_contact_links(soup),
        analyze_freshness(soup, schema_list),
        analyze_structured_content(soup),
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

    # Generate recommendations
    recommendations = _generate_aeo_recommendations(findings, brand)

    return {
        "findings": findings,
        "score": score,
        "recommendations": recommendations,
    }


def _generate_aeo_recommendations(findings: list, brand: str) -> list:
    """Map AEO findings to actionable recommendation strings."""
    rec_map = {
        "qa_structure": {
            BAD: ("HIGH", "Add a dedicated FAQ section with 5–10 questions AI users typically ask about your business."),
            WARNING: ("MED", "Expand your Q&A content — aim for 5+ clearly structured questions with direct answers."),
        },
        "faq_schema": {
            BAD: ("HIGH", "Add FAQPage JSON-LD schema to your FAQ section — this directly feeds structured data to AI engines."),
            WARNING: ("MED", "Upgrade your schema to FAQPage, Article, or HowTo type for maximum AI engine visibility."),
        },
        "authority": {
            BAD: ("HIGH", f"Add author bylines, publish dates, and contact information to establish trust with AI engines."),
            WARNING: ("MED", "Complete E-E-A-T signals: add any missing author/date/contact information."),
        },
        "entity_clarity": {
            BAD: ("HIGH", f"Add a clear opening statement: '{brand} is a [type of company] that [what you do] for [who you serve].'"),
            WARNING: ("MED", f"Strengthen brand definition — ensure '{brand}' appears in the first paragraph with a clear description."),
        },
        "content_density": {
            BAD: ("HIGH", "Expand page content to 500+ words. Thin pages give AI engines little to work with."),
            WARNING: ("MED", "Add more substantive content — explain what you do, who you serve, and why you're credible."),
        },
        "about_contact": {
            BAD: ("HIGH", "Add clearly linked About and Contact pages — these are foundational for AI entity recognition."),
            WARNING: ("MED", "Add the missing About or Contact page link to your navigation."),
        },
        "freshness": {
            WARNING: ("MED", "Add dateModified to your schema markup and update content regularly to signal freshness."),
            BAD: ("LOW", "Implement schema dateModified and review content at least annually."),
        },
        "structured_content": {
            BAD: ("HIGH", "Reformat key information as bullet lists or numbered steps — AI engines extract structured content much more reliably."),
            WARNING: ("MED", "Add more bullet lists, numbered steps, or comparison tables to key sections."),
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

    priority_order = {"HIGH": 0, "MED": 1, "LOW": 2}
    recommendations.sort(key=lambda x: priority_order.get(x["priority"], 3))
    return recommendations
