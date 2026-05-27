"""
scoring.py — Score calculation logic for SEO, AEO, and overall visibility.

Weights are defined in the project spec. The visibility score weights
AEO more heavily (60%) because that is the core purpose of this tool.
"""

import logging

logger = logging.getLogger(__name__)


def calculate_seo_score(findings: list) -> int:
    """
    Calculate SEO score from findings list.

    Score = sum(weight if good, weight*0.5 if warning, 0 if bad) / total_weight * 100

    Args:
        findings: List of finding dicts from seo_analyzer.run_seo_analysis().

    Returns:
        Integer score 0–100.
    """
    if not findings:
        return 0

    total_weight = sum(f.get("weight", 10) for f in findings)
    if total_weight == 0:
        return 0

    earned = 0.0
    for f in findings:
        weight = f.get("weight", 10)
        status = f.get("status", "bad")
        if status == "good":
            earned += weight
        elif status == "warning":
            earned += weight * 0.5
        # bad = 0 contribution

    return int(round(earned / total_weight * 100))


def calculate_aeo_score(findings: list) -> int:
    """
    Calculate AEO score from findings list.

    Uses the same logic as SEO scoring but applied to AEO-specific findings.

    Args:
        findings: List of finding dicts from aeo_analyzer.run_aeo_analysis().

    Returns:
        Integer score 0–100.
    """
    return calculate_seo_score(findings)  # Same formula, different data


def calculate_visibility_score(seo: int, aeo: int) -> int:
    """
    Calculate overall AI Search Visibility Score.

    Weighted: 40% SEO + 60% AEO (AEO is the focus of this tool).

    Args:
        seo: SEO score 0–100.
        aeo: AEO score 0–100.

    Returns:
        Integer visibility score 0–100.
    """
    score = (seo * 0.40) + (aeo * 0.60)
    return int(round(score))


def get_score_label(score: int) -> tuple:
    """
    Return a human-readable label and color for a score.

    Returns:
        Tuple of (label, color_name) where color_name is a Rich color.
    """
    if score >= 80:
        return ("Excellent", "bright_green")
    elif score >= 65:
        return ("Good", "green")
    elif score >= 50:
        return ("Needs Improvement", "yellow")
    elif score >= 30:
        return ("Poor", "red")
    else:
        return ("Critical", "bright_red")
