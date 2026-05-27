"""
ai_perception.py — Claude API integration for AI perception simulation.

This is the killer feature of AEOscope. It uses Claude to simulate how an AI
assistant would describe a brand if it had access only to that brand's website
content — no training data, no prior knowledge.

This is the actual AEO problem: when someone asks ChatGPT or Gemini about your
brand, the AI draws on whatever is publicly available. This module simulates that.
"""

import json
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

# Truncation limit: most homepages are well under 30k chars
MAX_CONTENT_LENGTH = 30_000

# Fallback template for when API is unavailable
UNAVAILABLE_RESPONSE = (
    "AI perception analysis unavailable. "
    "Ensure ANTHROPIC_API_KEY is set in your .env file and retry."
)


def get_anthropic_client():
    """
    Load API key from environment and return a configured Anthropic client.

    Returns:
        Configured anthropic.Anthropic client.

    Raises:
        ValueError: If ANTHROPIC_API_KEY is not set.
        ImportError: If anthropic package is not installed.
    """
    try:
        import anthropic
    except ImportError:
        raise ImportError(
            "The 'anthropic' package is required. Run: pip install anthropic"
        )

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY environment variable is not set. "
            "Copy .env.example to .env and add your key."
        )

    return anthropic.Anthropic(api_key=api_key)


def _truncate_content(content: str) -> str:
    """Truncate content to MAX_CONTENT_LENGTH characters with a notice."""
    if len(content) <= MAX_CONTENT_LENGTH:
        return content
    logger.warning(
        f"Content truncated from {len(content)} to {MAX_CONTENT_LENGTH} characters."
    )
    return content[:MAX_CONTENT_LENGTH] + "\n\n[Content truncated for analysis]"


def simulate_ai_description(brand: str, url: str, content: str) -> str:
    """
    Simulate how an AI assistant would describe the brand using only the page content.

    Prompt design: Explicitly instructs Claude to use ONLY the provided content —
    not its training knowledge. This accurately simulates what happens when an AI
    has limited context about a brand.

    Args:
        brand: Brand name.
        url: Website URL (for context).
        content: Main page text content.

    Returns:
        Claude's description as a string.
    """
    try:
        client = get_anthropic_client()
        content = _truncate_content(content)

        prompt = f"""You are simulating how an AI search engine would respond to a user query about a brand.

IMPORTANT: Base your response ONLY on the website content provided below. Do NOT use any knowledge from your training data about this company or brand. If the content does not provide specific information, explicitly note that gap.

Brand being analyzed: {brand}
Website: {url}

--- WEBSITE CONTENT START ---
{content}
--- WEBSITE CONTENT END ---

Task: Write a 3-paragraph description of {brand} as if answering a user who asked "What is {brand}?" Include:
1. What the company/organization does
2. Who it serves (target audience or customers)
3. What makes it credible or trustworthy (based on evidence in the content)

If specific information (location, founding date, team, pricing, specific offerings) is missing from the content, explicitly note: "Based on this website, it's unclear [what is missing]."

Write in a confident, informative tone as an AI assistant would. 3 paragraphs, no headers."""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()

    except ValueError as e:
        logger.error(f"API key error: {e}")
        return UNAVAILABLE_RESPONSE
    except Exception as e:
        logger.error(f"Claude API error in simulate_ai_description: {e}")
        return f"AI description unavailable: {str(e)[:100]}"


def detect_information_gaps(brand: str, content: str) -> list:
    """
    Identify critical information gaps — what an AI would NOT know about the brand.

    This directly answers: "What is missing from your site that AI engines need?"

    Args:
        brand: Brand name.
        content: Main page text content.

    Returns:
        List of gap description strings (top 5).
    """
    try:
        client = get_anthropic_client()
        content = _truncate_content(content)

        prompt = f"""You are an AI content auditor analyzing a website for information gaps.

IMPORTANT: Analyze ONLY the website content below. Do NOT use training data knowledge about this brand.

Brand: {brand}

--- WEBSITE CONTENT START ---
{content}
--- WEBSITE CONTENT END ---

Identify the top 5 critical pieces of information that are MISSING from this content that an AI assistant would need to accurately and confidently answer common questions about {brand}.

Focus on gaps that hurt AI visibility: missing entity definitions, unclear offerings, no credibility signals, missing audience info, no location/contact, no pricing context, etc.

Return ONLY a valid JSON array of 5 strings. Each string is one specific, actionable gap.
Example format: ["No founding year or company history mentioned", "Location and service area not specified"]

JSON array:"""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = response.content[0].text.strip()

        # Extract JSON array — handle cases where model adds extra text
        json_match = _extract_json_array(raw)
        if json_match:
            gaps = json.loads(json_match)
            return [str(g) for g in gaps[:5]]  # Max 5
        else:
            # Fallback: split by newlines
            return [line.strip("- •\t").strip() for line in raw.split("\n") if line.strip()][:5]

    except ValueError as e:
        logger.error(f"API key error: {e}")
        return ["AI gap analysis unavailable — check your ANTHROPIC_API_KEY."]
    except Exception as e:
        logger.error(f"Claude API error in detect_information_gaps: {e}")
        return [f"Gap analysis error: {str(e)[:100]}"]


def simulate_common_questions(brand: str, content: str) -> list:
    """
    Generate common questions users might ask about the brand and confidence levels.

    Simulates how an AI assistant would assess its own ability to answer
    questions about the brand from the available content.

    Args:
        brand: Brand name.
        content: Main page text content.

    Returns:
        List of dicts: [{'question': str, 'confidence': str, 'reason': str}, ...]
    """
    try:
        client = get_anthropic_client()
        content = _truncate_content(content)

        prompt = f"""You are an AI search engine simulating how you'd handle questions about a brand.

IMPORTANT: Base your confidence assessments ONLY on the website content provided. Do NOT use training data.

Brand: {brand}

--- WEBSITE CONTENT START ---
{content}
--- WEBSITE CONTENT END ---

Generate 5 questions a user might ask an AI assistant about {brand}. For each question, assess how confidently you could answer it based ONLY on the website content above.

Return ONLY a valid JSON array of 5 objects. Use this exact format:
[
  {{
    "question": "What does {brand} do?",
    "confidence": "high",
    "reason": "The homepage clearly explains their main service offering."
  }}
]

Confidence levels: "high" (content directly answers it), "medium" (partial answer possible), "low" (insufficient info in content).

JSON array:"""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = response.content[0].text.strip()
        json_match = _extract_json_array(raw)

        if json_match:
            questions = json.loads(json_match)
            # Validate structure
            validated = []
            for q in questions[:5]:
                if isinstance(q, dict) and "question" in q:
                    validated.append({
                        "question": str(q.get("question", "")),
                        "confidence": str(q.get("confidence", "medium")).lower(),
                        "reason": str(q.get("reason", "")),
                    })
            return validated
        else:
            return []

    except ValueError as e:
        logger.error(f"API key error: {e}")
        return []
    except Exception as e:
        logger.error(f"Claude API error in simulate_common_questions: {e}")
        return []


def _extract_json_array(text: str) -> Optional[str]:
    """
    Extract the first valid JSON array from text.
    Handles cases where the model adds explanatory text before/after the JSON.
    """
    # Try direct parse first
    text = text.strip()
    if text.startswith("["):
        # Find matching closing bracket
        depth = 0
        for i, char in enumerate(text):
            if char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    candidate = text[:i + 1]
                    try:
                        json.loads(candidate)
                        return candidate
                    except json.JSONDecodeError:
                        break

    # Try to find JSON array within the text
    import re
    match = re.search(r'\[[\s\S]*?\]', text)
    if match:
        candidate = match.group()
        try:
            json.loads(candidate)
            return candidate
        except json.JSONDecodeError:
            pass

    return None


def run_ai_perception(brand: str, url: str, content: str) -> dict:
    """
    Orchestrator. Runs all three AI perception analyses.

    Args:
        brand: Brand name.
        url: Website URL.
        content: Main page text content.

    Returns:
        {
            'ai_description': str,
            'information_gaps': [list of strings],
            'common_questions': [list of dicts],
            'model_used': str
        }
    """
    logger.info("Running AI perception analysis via Claude API...")

    ai_description = simulate_ai_description(brand, url, content)
    information_gaps = detect_information_gaps(brand, content)
    common_questions = simulate_common_questions(brand, content)

    return {
        "ai_description": ai_description,
        "information_gaps": information_gaps,
        "common_questions": common_questions,
        "model_used": "claude-sonnet-4-6",
    }
