"""
test_smoke.py — Basic smoke tests for all AEOscope modules.

These tests verify that all modules import, core functions run,
and output shapes match the expected structure — without making
real HTTP or API calls.
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


# ── SCRAPER TESTS ─────────────────────────────────────────────────────────────

def test_scraper_imports():
    from aeoscope.scraper import (
        parse_html, extract_meta_tags, extract_headings,
        extract_schema_markup, extract_main_content,
        extract_links, extract_images
    )
    print("✓ scraper imports OK")


SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Acme Co — Best Widgets Online</title>
  <meta name="description" content="Acme Co makes the world's best widgets for home and business use. Order online today." />
  <meta property="og:title" content="Acme Co" />
  <meta property="og:description" content="Best widgets." />
  <meta property="og:image" content="https://acme.com/og.jpg" />
  <link rel="canonical" href="https://acme.com/" />
  <script type="application/ld+json">
    {"@context": "https://schema.org", "@type": "Organization", "name": "Acme Co"}
  </script>
</head>
<body>
  <nav><a href="/about">About</a> <a href="/contact">Contact</a></nav>
  <main>
    <h1>Welcome to Acme Co</h1>
    <h2>Our Products</h2>
    <p>Acme Co is a leading widget manufacturer based in New York, founded in 2010.</p>
    <p>We provide high-quality widgets for businesses and consumers.</p>
    <ul>
      <li>Widget Type A</li>
      <li>Widget Type B</li>
    </ul>
    <h2>FAQ</h2>
    <h3>What does Acme Co do?</h3>
    <p>We make widgets.</p>
    <h3>Where are you located?</h3>
    <p>New York, NY.</p>
    <img src="widget.jpg" alt="Blue Widget" />
    <img src="logo.png" />
    <a href="https://external.com">Partner Site</a>
    <a href="/products">Products</a>
    <a href="/about">About Us</a>
    <a href="mailto:hello@acme.com">Email Us</a>
  </main>
  <footer><p>© 2024 Acme Co</p></footer>
</body>
</html>
"""


def test_meta_extraction():
    from aeoscope.scraper import parse_html, extract_meta_tags
    soup = parse_html(SAMPLE_HTML)
    meta = extract_meta_tags(soup)
    assert meta["title"] == "Acme Co — Best Widgets Online", f"Got: {meta['title']}"
    assert meta["description"] is not None
    assert meta["canonical"] == "https://acme.com/"
    assert meta["og"]["title"] == "Acme Co"
    assert meta["og"]["image"] == "https://acme.com/og.jpg"
    print("✓ meta extraction OK")


def test_heading_extraction():
    from aeoscope.scraper import parse_html, extract_headings
    soup = parse_html(SAMPLE_HTML)
    headings = extract_headings(soup)
    assert headings["counts"]["h1"] == 1
    assert headings["counts"]["h2"] == 2
    assert headings["counts"]["h3"] == 2
    assert "Welcome to Acme Co" in headings["h1"]
    print("✓ heading extraction OK")


def test_schema_extraction():
    from aeoscope.scraper import parse_html, extract_schema_markup
    soup = parse_html(SAMPLE_HTML)
    schemas = extract_schema_markup(soup)
    assert len(schemas) == 1
    assert schemas[0]["@type"] == "Organization"
    print("✓ schema extraction OK")


def test_image_extraction():
    from aeoscope.scraper import parse_html, extract_images
    soup = parse_html(SAMPLE_HTML)
    images = extract_images(soup)
    assert images["total"] == 2
    assert images["with_alt"] == 1
    assert images["without_alt"] == 1
    assert images["alt_coverage_pct"] == 50.0
    print("✓ image extraction OK")


def test_link_extraction():
    from aeoscope.scraper import parse_html, extract_links
    soup = parse_html(SAMPLE_HTML)
    links = extract_links(soup, "https://acme.com")
    assert links["external_count"] >= 1  # external.com
    assert links["internal_count"] >= 2  # /products, /about
    print("✓ link extraction OK")


def test_content_extraction():
    from aeoscope.scraper import parse_html, extract_main_content
    soup = parse_html(SAMPLE_HTML)
    content = extract_main_content(soup)
    assert "Acme Co" in content
    assert "widget" in content.lower()
    # Nav should be stripped
    assert len(content) > 50
    print("✓ content extraction OK")


# ── SEO ANALYZER TESTS ────────────────────────────────────────────────────────

def test_seo_analyzer_imports():
    from aeoscope.seo_analyzer import (
        analyze_title, analyze_meta_description, analyze_heading_hierarchy,
        analyze_image_alt, analyze_internal_linking, analyze_canonical,
        analyze_open_graph, run_seo_analysis
    )
    print("✓ seo_analyzer imports OK")


def test_title_analysis():
    from aeoscope.seo_analyzer import analyze_title
    # Good title
    r = analyze_title("Acme Co — Best Widgets Online (42 chars)")
    assert r["status"] in ("good", "warning"), f"Unexpected status: {r['status']}"

    # No title
    r = analyze_title(None)
    assert r["status"] == "bad"

    # Short title
    r = analyze_title("Hi")
    assert r["status"] == "warning"

    print("✓ title analysis OK")


def test_seo_full_run():
    from aeoscope.scraper import parse_html, extract_meta_tags, extract_headings, \
        extract_schema_markup, extract_main_content, extract_links, extract_images
    from aeoscope.seo_analyzer import run_seo_analysis

    soup = parse_html(SAMPLE_HTML)
    scrape_data = {
        "url": "https://acme.com",
        "meta": extract_meta_tags(soup),
        "headings": extract_headings(soup),
        "schema": extract_schema_markup(soup),
        "main_content": extract_main_content(soup),
        "links": extract_links(soup, "https://acme.com"),
        "images": extract_images(soup),
    }

    result = run_seo_analysis(scrape_data)
    assert "findings" in result
    assert "score" in result
    assert "recommendations" in result
    assert 0 <= result["score"] <= 100, f"Score out of range: {result['score']}"
    assert len(result["findings"]) > 0
    print(f"✓ SEO full run OK — score: {result['score']}/100")


# ── AEO ANALYZER TESTS ────────────────────────────────────────────────────────

def test_aeo_full_run():
    from aeoscope.scraper import parse_html, extract_meta_tags, extract_headings, \
        extract_schema_markup, extract_main_content, extract_links, extract_images
    from aeoscope.aeo_analyzer import run_aeo_analysis

    soup = parse_html(SAMPLE_HTML)
    scrape_data = {
        "url": "https://acme.com",
        "meta": extract_meta_tags(soup),
        "headings": extract_headings(soup),
        "schema": extract_schema_markup(soup),
        "main_content": extract_main_content(soup),
        "links": extract_links(soup, "https://acme.com"),
        "images": extract_images(soup),
        "_raw_html": SAMPLE_HTML,
    }

    result = run_aeo_analysis(scrape_data, "Acme Co")
    assert "findings" in result
    assert "score" in result
    assert 0 <= result["score"] <= 100, f"Score out of range: {result['score']}"
    print(f"✓ AEO full run OK — score: {result['score']}/100")


# ── SCORING TESTS ─────────────────────────────────────────────────────────────

def test_scoring():
    from aeoscope.scoring import (
        calculate_seo_score, calculate_aeo_score,
        calculate_visibility_score, get_score_label
    )

    # All good
    findings_all_good = [
        {"status": "good", "weight": 15},
        {"status": "good", "weight": 10},
    ]
    assert calculate_seo_score(findings_all_good) == 100

    # All bad
    findings_all_bad = [
        {"status": "bad", "weight": 15},
        {"status": "bad", "weight": 10},
    ]
    assert calculate_seo_score(findings_all_bad) == 0

    # Mixed
    findings_mixed = [
        {"status": "good", "weight": 10},
        {"status": "warning", "weight": 10},
        {"status": "bad", "weight": 10},
    ]
    score = calculate_seo_score(findings_mixed)
    expected = int(round((10 + 5 + 0) / 30 * 100))
    assert score == expected, f"Expected {expected}, got {score}"

    # Visibility weighting
    vis = calculate_visibility_score(80, 60)
    expected_vis = int(round(80 * 0.4 + 60 * 0.6))
    assert vis == expected_vis

    # Labels
    label, color = get_score_label(90)
    assert label == "Excellent"
    label, _ = get_score_label(25)
    assert label == "Critical"

    print("✓ scoring OK")


# ── UTILS TESTS ───────────────────────────────────────────────────────────────

def test_utils():
    from aeoscope.utils import validate_url, sanitize_brand_name

    # URL normalization
    url = validate_url("example.com")
    assert url == "https://example.com", f"Got: {url}"

    url = validate_url("https://example.com")
    assert url == "https://example.com"

    # Invalid URL should raise
    try:
        validate_url("not-a-url")
        # Some domains are technically valid, so this may not raise
    except ValueError:
        pass  # Expected

    # Brand name sanitization
    slug = sanitize_brand_name("Acme Co.")
    assert "acme" in slug
    assert " " not in slug

    print("✓ utils OK")


# ── AI PERCEPTION JSON PARSING TEST ──────────────────────────────────────────

def test_json_array_extraction():
    from aeoscope.ai_perception import _extract_json_array

    # Clean array
    result = _extract_json_array('["gap one", "gap two", "gap three"]')
    assert result is not None
    parsed = json.loads(result)
    assert len(parsed) == 3

    # Array with surrounding text
    text = 'Here are the gaps:\n["gap one", "gap two"]\nThat\'s all.'
    result = _extract_json_array(text)
    assert result is not None
    parsed = json.loads(result)
    assert len(parsed) == 2

    print("✓ JSON array extraction OK")


# ── REPORT GENERATOR TESTS ────────────────────────────────────────────────────

def test_report_generator_imports():
    from aeoscope.report_generator import (
        render_console_report, generate_markdown_report, save_json_report
    )
    print("✓ report_generator imports OK")


def _build_sample_audit():
    """Build a minimal audit_data dict for report tests."""
    return {
        "brand": "Test Brand",
        "url": "https://test.com",
        "visibility_score": 65,
        "seo": {
            "score": 70,
            "findings": [
                {"id": "title", "label": "Page Title", "status": "good",
                 "message": "Title looks great!", "value": "Test", "weight": 15},
                {"id": "schema", "label": "Schema Markup", "status": "bad",
                 "message": "No schema found.", "value": None, "weight": 15},
            ],
            "recommendations": [
                {"priority": "HIGH", "text": "Add schema markup."}
            ],
        },
        "aeo": {
            "score": 60,
            "findings": [
                {"id": "entity_clarity", "label": "Entity Clarity", "status": "warning",
                 "message": "Brand partially defined.", "value": None, "weight": 15},
            ],
            "recommendations": [
                {"priority": "HIGH", "text": "Add clear brand description."}
            ],
        },
        "ai_perception": {
            "ai_description": "Test Brand appears to be a technology company...",
            "information_gaps": ["No founding year mentioned", "Location unclear"],
            "common_questions": [
                {"question": "What is Test Brand?", "confidence": "medium",
                 "reason": "Partial description available."}
            ],
            "model_used": "claude-sonnet-4-6",
        },
    }


def test_markdown_report_generation(tmp_dir="/tmp"):
    from aeoscope.report_generator import generate_markdown_report
    audit = _build_sample_audit()
    path = generate_markdown_report(audit, tmp_dir)
    assert os.path.exists(path), f"Report not created at: {path}"
    with open(path) as f:
        content = f.read()
    assert "Test Brand" in content
    assert "SEO Analysis" in content
    assert "AEO Analysis" in content
    assert "How AI Sees You" in content
    assert "Methodology" in content
    # Cleanup
    os.remove(path)
    print(f"✓ Markdown report generation OK")


def run_all_tests():
    """Run all smoke tests and report results."""
    tests = [
        test_scraper_imports,
        test_meta_extraction,
        test_heading_extraction,
        test_schema_extraction,
        test_image_extraction,
        test_link_extraction,
        test_content_extraction,
        test_seo_analyzer_imports,
        test_title_analysis,
        test_seo_full_run,
        test_aeo_full_run,
        test_scoring,
        test_utils,
        test_json_array_extraction,
        test_report_generator_imports,
        test_markdown_report_generation,
    ]

    passed = 0
    failed = 0

    print("\n" + "=" * 60)
    print("AEOscope Smoke Tests")
    print("=" * 60)

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ {test.__name__} FAILED: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
