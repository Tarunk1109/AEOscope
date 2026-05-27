"""
report_generator.py — Console and Markdown report generation.

Produces both:
1. A beautifully formatted Rich console summary
2. A saved Markdown report ready to share with clients
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Status icons for console and markdown
STATUS_ICONS = {
    "good": "✓",
    "warning": "⚠",
    "bad": "✗",
}

STATUS_COLORS = {
    "good": "green",
    "warning": "yellow",
    "bad": "red",
}

PRIORITY_COLORS = {
    "HIGH": "bright_red",
    "MED": "yellow",
    "LOW": "cyan",
}

PRIORITY_ICONS = {
    "HIGH": "🔴",
    "MED": "🟡",
    "LOW": "🔵",
}

CONFIDENCE_COLORS = {
    "high": "green",
    "medium": "yellow",
    "low": "red",
}

CONFIDENCE_ICONS = {
    "high": "🟢",
    "medium": "🟡",
    "low": "🔴",
}


def render_console_report(audit_data: dict) -> None:
    """
    Render a beautiful, color-coded console report using the Rich library.

    Args:
        audit_data: Full audit dict from main.py orchestration.
    """
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.rule import Rule
    from rich import box
    from rich.columns import Columns

    console = Console()
    brand = audit_data.get("brand", "Unknown")
    url = audit_data.get("url", "")
    date = datetime.now().strftime("%Y-%m-%d")
    visibility_score = audit_data.get("visibility_score", 0)
    seo = audit_data.get("seo", {})
    aeo = audit_data.get("aeo", {})
    ai_perception = audit_data.get("ai_perception")

    # ── HEADER ────────────────────────────────────────────────────────────────
    console.print()
    header = Text()
    header.append("  AEOscope  ", style="bold white on dark_blue")
    header.append("  AI Search Visibility Audit", style="bold cyan")
    console.print(Panel(
        f"[bold]{brand}[/bold]\n[dim]{url}[/dim]\n[dim]Audited: {date}[/dim]",
        title="[bold white]🔍 AEOscope — AI Search Visibility Auditor[/bold white]",
        border_style="blue",
        padding=(1, 4),
    ))

    # ── VISIBILITY SCORE ──────────────────────────────────────────────────────
    from aeoscope.scoring import get_score_label
    label, color = get_score_label(visibility_score)
    score_bar = _build_score_bar(visibility_score, color)

    seo_label, seo_color = get_score_label(seo.get("score", 0))
    aeo_label, aeo_color = get_score_label(aeo.get("score", 0))

    console.print()
    console.print(Panel(
        f"[bold {color}]{visibility_score}/100[/bold {color}]  {score_bar}  [{color}]{label}[/{color}]\n"
        f"\n  [dim]SEO Score:[/dim]  [{seo_color}]{seo.get('score', 0)}/100[/{seo_color}]   "
        f"[dim]AEO Score:[/dim]  [{aeo_color}]{aeo.get('score', 0)}/100[/{aeo_color}]",
        title="[bold]OVERALL VISIBILITY SCORE[/bold]",
        border_style=color,
        padding=(0, 2),
    ))

    # ── SEO FINDINGS ──────────────────────────────────────────────────────────
    console.print()
    seo_table = Table(
        title=f"[bold]SEO Analysis[/bold]  —  Score: [{seo_color}]{seo.get('score', 0)}/100[/{seo_color}]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold dim",
        border_style="blue",
        padding=(0, 1),
    )
    seo_table.add_column("", width=3, no_wrap=True)
    seo_table.add_column("Check", style="bold", min_width=22)
    seo_table.add_column("Finding", min_width=50)

    for finding in seo.get("findings", []):
        status = finding["status"]
        icon = STATUS_ICONS[status]
        color_s = STATUS_COLORS[status]
        seo_table.add_row(
            f"[{color_s}]{icon}[/{color_s}]",
            f"[{color_s}]{finding['label']}[/{color_s}]",
            finding["message"],
        )
    console.print(seo_table)

    # ── AEO FINDINGS ──────────────────────────────────────────────────────────
    console.print()
    aeo_table = Table(
        title=f"[bold]AEO Analysis[/bold]  —  Score: [{aeo_color}]{aeo.get('score', 0)}/100[/{aeo_color}]",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold dim",
        border_style="magenta",
        padding=(0, 1),
    )
    aeo_table.add_column("", width=3, no_wrap=True)
    aeo_table.add_column("Check", style="bold", min_width=28)
    aeo_table.add_column("Finding", min_width=50)

    for finding in aeo.get("findings", []):
        status = finding["status"]
        icon = STATUS_ICONS[status]
        color_s = STATUS_COLORS[status]
        aeo_table.add_row(
            f"[{color_s}]{icon}[/{color_s}]",
            f"[{color_s}]{finding['label']}[/{color_s}]",
            finding["message"],
        )
    console.print(aeo_table)

    # ── AI PERCEPTION ─────────────────────────────────────────────────────────
    if ai_perception:
        console.print()
        ai_desc = ai_perception.get("ai_description", "Unavailable")
        # Wrap long description for display
        console.print(Panel(
            ai_desc,
            title="[bold cyan]🤖 How AI Sees You[/bold cyan]  [dim](Claude's view, based only on your content)[/dim]",
            border_style="cyan",
            padding=(1, 2),
        ))

        # Information gaps
        gaps = ai_perception.get("information_gaps", [])
        if gaps:
            console.print()
            gap_text = "\n".join(f"  [red]•[/red] {g}" for g in gaps)
            console.print(Panel(
                gap_text,
                title="[bold red]⚠ Information Gaps[/bold red]  [dim](What AI doesn't know about you)[/dim]",
                border_style="red",
                padding=(1, 1),
            ))

        # Common questions
        questions = ai_perception.get("common_questions", [])
        if questions:
            console.print()
            q_table = Table(
                title="[bold]Common Questions — AI Confidence Simulation[/bold]",
                box=box.SIMPLE_HEAVY,
                border_style="dim",
                padding=(0, 1),
            )
            q_table.add_column("", width=3)
            q_table.add_column("Question", min_width=40)
            q_table.add_column("Confidence", width=10, justify="center")
            q_table.add_column("Reason", min_width=35)

            for q in questions:
                conf = q.get("confidence", "medium").lower()
                conf_color = CONFIDENCE_COLORS.get(conf, "white")
                conf_icon = CONFIDENCE_ICONS.get(conf, "⚪")
                q_table.add_row(
                    conf_icon,
                    q.get("question", ""),
                    f"[{conf_color}]{conf.upper()}[/{conf_color}]",
                    q.get("reason", ""),
                )
            console.print(q_table)

    # ── RECOMMENDATIONS ───────────────────────────────────────────────────────
    console.print()
    all_recs = []
    all_recs.extend(seo.get("recommendations", []))
    all_recs.extend(aeo.get("recommendations", []))

    # Sort combined: HIGH > MED > LOW, dedup
    priority_order = {"HIGH": 0, "MED": 1, "LOW": 2}
    seen = set()
    unique_recs = []
    for r in sorted(all_recs, key=lambda x: priority_order.get(x.get("priority", "LOW"), 3)):
        if r["text"] not in seen:
            seen.add(r["text"])
            unique_recs.append(r)

    top_recs = unique_recs[:10]

    if top_recs:
        rec_text = ""
        for i, rec in enumerate(top_recs, 1):
            priority = rec.get("priority", "MED")
            p_color = PRIORITY_COLORS.get(priority, "white")
            p_icon = PRIORITY_ICONS.get(priority, "⚪")
            rec_text += f"  {i:2}. {p_icon} [{p_color}][{priority}][/{p_color}]  {rec['text']}\n"

        console.print(Panel(
            rec_text.rstrip(),
            title="[bold]📋 Top Recommendations[/bold]  [dim](sorted by impact)[/dim]",
            border_style="white",
            padding=(1, 1),
        ))

    console.print()


def _build_score_bar(score: int, color: str, width: int = 20) -> str:
    """Build a visual score bar string for Rich console."""
    filled = int(score / 100 * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{color}]{bar}[/{color}]"


def generate_markdown_report(audit_data: dict, output_dir: str = "reports/") -> str:
    """
    Generate a comprehensive Markdown report and save it to disk.

    Args:
        audit_data: Full audit dict.
        output_dir: Directory to save the report.

    Returns:
        File path of the saved report.
    """
    brand = audit_data.get("brand", "unknown")
    url = audit_data.get("url", "")
    date_str = datetime.now().strftime("%Y-%m-%d")
    date_display = datetime.now().strftime("%B %d, %Y")
    visibility_score = audit_data.get("visibility_score", 0)
    seo = audit_data.get("seo", {})
    aeo = audit_data.get("aeo", {})
    ai_perception = audit_data.get("ai_perception")

    from aeoscope.scoring import get_score_label
    vis_label, _ = get_score_label(visibility_score)
    seo_label, _ = get_score_label(seo.get("score", 0))
    aeo_label, _ = get_score_label(aeo.get("score", 0))

    # Build combined recommendations
    all_recs = []
    all_recs.extend(seo.get("recommendations", []))
    all_recs.extend(aeo.get("recommendations", []))
    priority_order = {"HIGH": 0, "MED": 1, "LOW": 2}
    seen = set()
    unique_recs = []
    for r in sorted(all_recs, key=lambda x: priority_order.get(x.get("priority", "LOW"), 3)):
        if r["text"] not in seen:
            seen.add(r["text"])
            unique_recs.append(r)
    top_recs = unique_recs[:10]

    lines = []

    # ── 1. HEADER ────────────────────────────────────────────────────────────
    brand_slug = brand.lower().replace(" ", "_")
    lines += [
        f"# AEOscope Audit: {brand}",
        "",
        f"**URL:** {url}  ",
        f"**Audit Date:** {date_display}  ",
        f"**Generated by:** AEOscope v1.0 — AI Search Visibility Auditor  ",
        "",
        "---",
        "",
    ]

    # ── 2. EXECUTIVE SUMMARY ─────────────────────────────────────────────────
    lines += [
        "## Executive Summary",
        "",
        f"| Metric | Score | Status |",
        f"|--------|-------|--------|",
        f"| 🔍 Overall Visibility | **{visibility_score}/100** | {vis_label} |",
        f"| 🔎 SEO Score | **{seo.get('score', 0)}/100** | {seo_label} |",
        f"| 🤖 AEO Score | **{aeo.get('score', 0)}/100** | {aeo_label} |",
        "",
        _generate_verdict(visibility_score, seo.get("score", 0), aeo.get("score", 0), brand),
        "",
        "---",
        "",
    ]

    # ── 3. SEO ANALYSIS ───────────────────────────────────────────────────────
    lines += [
        "## SEO Analysis",
        "",
        f"**Score: {seo.get('score', 0)}/100** — {seo_label}",
        "",
        "| Status | Check | Finding |",
        "|--------|-------|---------|",
    ]
    for finding in seo.get("findings", []):
        icon = STATUS_ICONS.get(finding["status"], "?")
        lines.append(
            f"| {icon} | **{finding['label']}** | {finding['message']} |"
        )
    lines.append("")

    if seo.get("recommendations"):
        lines += ["### SEO Recommendations", ""]
        for rec in seo["recommendations"]:
            lines.append(
                f"- **[{rec['priority']}]** {rec['text']}"
            )
        lines.append("")

    lines += ["---", ""]

    # ── 4. AEO ANALYSIS ───────────────────────────────────────────────────────
    lines += [
        "## AEO Analysis",
        "",
        f"**Score: {aeo.get('score', 0)}/100** — {aeo_label}",
        "",
        "| Status | Check | Finding |",
        "|--------|-------|---------|",
    ]
    for finding in aeo.get("findings", []):
        icon = STATUS_ICONS.get(finding["status"], "?")
        lines.append(
            f"| {icon} | **{finding['label']}** | {finding['message']} |"
        )
    lines.append("")

    if aeo.get("recommendations"):
        lines += ["### AEO Recommendations", ""]
        for rec in aeo["recommendations"]:
            lines.append(
                f"- **[{rec['priority']}]** {rec['text']}"
            )
        lines.append("")

    lines += ["---", ""]

    # ── 5. AI PERCEPTION ─────────────────────────────────────────────────────
    if ai_perception:
        lines += [
            "## How AI Sees You",
            "",
            "> *The following is a simulation of how an AI assistant would describe "
            f"{brand} using ONLY the content found on this website. "
            "This mirrors what happens when ChatGPT, Gemini, or Perplexity encounter your site "
            "without prior training knowledge of your brand.*",
            "",
        ]

        ai_desc = ai_perception.get("ai_description", "Unavailable")
        if ai_desc and ai_desc != "Unavailable":
            lines += [
                "### AI-Generated Brand Description",
                "",
                ai_desc,
                "",
            ]

        # ── 6. INFORMATION GAPS ──────────────────────────────────────────────
        gaps = ai_perception.get("information_gaps", [])
        if gaps:
            lines += [
                "### Information Gaps",
                "",
                f"The following critical information is **missing** from {brand}'s website, "
                "limiting how accurately AI assistants can answer questions about your brand:",
                "",
            ]
            for gap in gaps:
                lines.append(f"- {gap}")
            lines.append("")

        # ── 7. COMMON QUESTIONS ──────────────────────────────────────────────
        questions = ai_perception.get("common_questions", [])
        if questions:
            lines += [
                "### Common Questions — AI Confidence Simulation",
                "",
                f"*How confidently can AI answer these questions about {brand} based on the site content?*",
                "",
                "| Question | AI Confidence | Reason |",
                "|----------|---------------|--------|",
            ]
            for q in questions:
                conf = q.get("confidence", "medium").lower()
                conf_icon = CONFIDENCE_ICONS.get(conf, "⚪")
                lines.append(
                    f"| {q.get('question', '')} | {conf_icon} {conf.upper()} | {q.get('reason', '')} |"
                )
            lines.append("")

        lines += ["---", ""]

    # ── 8. TOP RECOMMENDATIONS ───────────────────────────────────────────────
    if top_recs:
        lines += [
            "## Top Recommendations",
            "",
            "*Prioritized by estimated impact on AI search visibility. Tackle HIGH items first.*",
            "",
        ]
        for i, rec in enumerate(top_recs, 1):
            priority = rec.get("priority", "MED")
            p_icon = PRIORITY_ICONS.get(priority, "⚪")
            lines.append(f"{i}. {p_icon} **[{priority}]** {rec['text']}")
        lines.append("")
        lines += ["---", ""]

    # ── 9. METHODOLOGY ───────────────────────────────────────────────────────
    lines += [
        "## Methodology",
        "",
        "### How Scores Are Calculated",
        "",
        "**SEO Score (40% of Visibility Score):** Evaluates 8 traditional SEO signals: "
        "title tag, meta description, heading hierarchy, image alt text, canonical tag, "
        "Open Graph tags, internal linking, and schema markup presence.",
        "",
        "**AEO Score (60% of Visibility Score):** Evaluates 8 signals specific to AI engine "
        "optimization: Q&A content structure, AEO-relevant schema (FAQPage/Article/HowTo), "
        "E-E-A-T authority signals, brand entity clarity, content density, About/Contact pages, "
        "content freshness, and structured formatting (lists/tables).",
        "",
        "Each signal is weighted and scored as: Good = full weight, Warning = 50% weight, "
        "Bad = 0 weight. Final score = earned points / total points × 100.",
        "",
        "**AI Perception Analysis:** Claude (`claude-sonnet-4-6`) is given only the website's "
        "text content and asked to describe the brand, identify gaps, and simulate confidence "
        "levels for common questions — using NO prior training knowledge of the brand.",
        "",
        "---",
        "",
        f"*Report generated by [AEOscope](https://github.com/tarunkarnati/aeoscope) on {date_display}*  ",
        "*AEOscope v1.0 — See your brand through the eyes of AI.*",
        "",
    ]

    # Write to file
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{brand_slug}_{date_str}.md"
    output_path = os.path.join(output_dir, filename)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"Markdown report saved to: {output_path}")
    return output_path


def save_json_report(audit_data: dict, output_path: str) -> str:
    """
    Save raw audit data as JSON for further processing or integration.

    Args:
        audit_data: Full audit dict.
        output_path: Full file path to save JSON.

    Returns:
        File path on success.
    """
    try:
        # Remove _raw_html from JSON output (too large)
        clean = {k: v for k, v in audit_data.items() if k != "_raw_html"}
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(clean, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"JSON report saved to: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Failed to save JSON report: {e}")
        return ""


def _generate_verdict(visibility: int, seo: int, aeo: int, brand: str) -> str:
    """Generate a 2-sentence executive verdict based on scores."""
    if visibility >= 80:
        return (
            f"{brand} has strong AI search visibility with both solid SEO fundamentals "
            f"and excellent AEO signals. Focus on maintaining freshness and expanding "
            f"structured content to sustain this position."
        )
    elif visibility >= 65:
        return (
            f"{brand} has good baseline SEO but moderate AI visibility. "
            f"The highest-impact improvements are adding structured schema markup and "
            f"FAQ content that AI engines can directly extract and cite."
        )
    elif visibility >= 50:
        return (
            f"{brand} has a mixed profile — some SEO basics are in place but "
            f"AI engines would struggle to confidently describe or recommend this brand. "
            f"Prioritizing AEO improvements (schema, FAQ, entity clarity) will yield the fastest gains."
        )
    elif visibility >= 30:
        return (
            f"{brand} has significant gaps in both SEO and AEO readiness. "
            f"AI assistants have limited ability to answer questions about this brand from the current content. "
            f"Address the HIGH priority recommendations immediately."
        )
    else:
        return (
            f"{brand}'s website has critical visibility issues. AI search engines have very limited "
            f"ability to understand, describe, or recommend this brand. "
            f"A comprehensive content and schema overhaul is needed."
        )
