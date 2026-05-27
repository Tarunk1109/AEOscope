"""
main.py — AEOscope CLI entry point.

Usage:
    python main.py --url https://example.com --brand "Example Co"
    python main.py --url https://example.com --brand "Example Co" --no-ai
    python main.py --url https://example.com --brand "Example Co" --output reports/ --verbose
"""

import argparse
import sys
import os

# Load .env file before anything else
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv optional


def main():
    parser = argparse.ArgumentParser(
        description="AEOscope — AI Search Visibility Auditor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --url https://example.com --brand "Example Co"
  python main.py --url https://mybakery.com --brand "My Bakery" --no-ai
  python main.py --url https://example.com --brand "Example" --output ./reports --json

See your brand through the eyes of AI.
        """,
    )
    parser.add_argument(
        "--url",
        required=True,
        help="Website URL to audit (e.g., https://example.com)",
    )
    parser.add_argument(
        "--brand",
        required=True,
        help="Brand name (e.g., 'Example Co')",
    )
    parser.add_argument(
        "--output",
        default="reports/",
        help="Output directory for reports (default: reports/)",
    )
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Skip Claude API calls — runs faster, no API key needed",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Also save raw JSON report alongside the Markdown report",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed debug output",
    )

    args = parser.parse_args()

    # Setup logging
    from aeoscope.utils import setup_logging, validate_url
    setup_logging(args.verbose)

    # Validate and normalize URL
    try:
        url = validate_url(args.url)
    except ValueError as e:
        print(f"\n❌ {e}", file=sys.stderr)
        sys.exit(1)

    brand = args.brand.strip()
    if not brand:
        print("\n❌ Brand name cannot be empty.", file=sys.stderr)
        sys.exit(1)

    # Rich console for progress messages
    try:
        from rich.console import Console
        from rich.progress import Progress, SpinnerColumn, TextColumn
        console = Console()
        use_rich = True
    except ImportError:
        use_rich = False

    def status(msg: str):
        if use_rich:
            console.print(f"[dim]  →[/dim] {msg}")
        else:
            print(f"  → {msg}")

    if use_rich:
        console.print(f"\n[bold blue]AEOscope[/bold blue] [dim]— auditing[/dim] [bold]{url}[/bold]\n")
    else:
        print(f"\nAEOscope — auditing {url}\n")

    # ── STEP 1: SCRAPE ────────────────────────────────────────────────────────
    status("Fetching and parsing website...")
    try:
        from aeoscope.scraper import scrape_site
        scrape_data = scrape_site(url)
        word_count = len(scrape_data.get("main_content", "").split())
        status(f"Scraped {scrape_data.get('html_length', 0):,} bytes | "
               f"{word_count:,} words of content | "
               f"{scrape_data['links']['internal_count']} internal links")
    except Exception as e:
        print(f"\n❌ Failed to fetch {url}: {e}", file=sys.stderr)
        print("  Check that the URL is correct and accessible.", file=sys.stderr)
        sys.exit(1)

    # ── STEP 2: SEO ANALYSIS ──────────────────────────────────────────────────
    status("Running SEO analysis...")
    try:
        from aeoscope.seo_analyzer import run_seo_analysis
        seo_results = run_seo_analysis(scrape_data)
        status(f"SEO score: {seo_results['score']}/100")
    except Exception as e:
        print(f"\n❌ SEO analysis failed: {e}", file=sys.stderr)
        sys.exit(1)

    # ── STEP 3: AEO ANALYSIS ──────────────────────────────────────────────────
    status("Running AEO analysis...")
    try:
        from aeoscope.aeo_analyzer import run_aeo_analysis
        aeo_results = run_aeo_analysis(scrape_data, brand)
        status(f"AEO score: {aeo_results['score']}/100")
    except Exception as e:
        print(f"\n❌ AEO analysis failed: {e}", file=sys.stderr)
        sys.exit(1)

    # ── STEP 4: AI PERCEPTION ─────────────────────────────────────────────────
    ai_results = None
    if not args.no_ai:
        status("Running AI perception analysis via Claude API...")
        try:
            from aeoscope.ai_perception import run_ai_perception
            ai_results = run_ai_perception(
                brand, url, scrape_data.get("main_content", "")
            )
            status("AI perception analysis complete.")
        except Exception as e:
            if use_rich:
                console.print(f"  [yellow]⚠ AI analysis skipped: {e}[/yellow]")
            else:
                print(f"  ⚠ AI analysis skipped: {e}")
    else:
        status("Skipping AI analysis (--no-ai flag set).")

    # ── STEP 5: SCORING ───────────────────────────────────────────────────────
    from aeoscope.scoring import calculate_visibility_score
    visibility_score = calculate_visibility_score(
        seo_results["score"], aeo_results["score"]
    )

    # ── STEP 6: ASSEMBLE AUDIT DATA ───────────────────────────────────────────
    audit_data = {
        "brand": brand,
        "url": url,
        "seo": seo_results,
        "aeo": aeo_results,
        "ai_perception": ai_results,
        "visibility_score": visibility_score,
    }

    # ── STEP 7: RENDER CONSOLE REPORT ─────────────────────────────────────────
    from aeoscope.report_generator import render_console_report, generate_markdown_report, save_json_report
    render_console_report(audit_data)

    # ── STEP 8: SAVE REPORTS ──────────────────────────────────────────────────
    try:
        report_path = generate_markdown_report(audit_data, args.output)
        if use_rich:
            console.print(f"[green]✓[/green] Markdown report saved to: [bold]{report_path}[/bold]")
        else:
            print(f"✓ Report saved to: {report_path}")
    except Exception as e:
        print(f"⚠ Failed to save Markdown report: {e}", file=sys.stderr)

    if args.json:
        try:
            from datetime import datetime
            from aeoscope.utils import sanitize_brand_name
            date_str = datetime.now().strftime("%Y-%m-%d")
            brand_slug = sanitize_brand_name(brand)
            json_path = os.path.join(args.output, f"{brand_slug}_{date_str}.json")
            save_json_report(audit_data, json_path)
            if use_rich:
                console.print(f"[green]✓[/green] JSON report saved to: [bold]{json_path}[/bold]")
            else:
                print(f"✓ JSON saved to: {json_path}")
        except Exception as e:
            print(f"⚠ Failed to save JSON report: {e}", file=sys.stderr)

    if use_rich:
        console.print()


if __name__ == "__main__":
    main()
