# AEOscope 🔍

> **See your brand through the eyes of AI.**

AEOscope audits any website for both traditional SEO and modern **Answer Engine Optimization (AEO)**, then uses the Claude API to simulate exactly how AI search engines (ChatGPT, Gemini, Perplexity, Claude) perceive your brand based on your actual website content.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Claude API](https://img.shields.io/badge/Claude-claude--sonnet--4--6-orange.svg)](https://anthropic.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## Why AEOscope?

Search has fundamentally changed. People increasingly get answers from **AI assistants** — not blue links. When someone asks ChatGPT *"What is [your company]?"*, the AI draws on whatever it can find from your website. Traditional SEO tools optimize for Google's ranking algorithm. **AEOscope optimizes for AI understanding.**

| Traditional SEO Tools | AEOscope |
|-----------------------|----------|
| Optimize for Google's ranking algorithm | Optimize for AI assistant comprehension |
| Focus on keywords & backlinks | Focus on entity clarity & structured content |
| Can't simulate AI perception | Simulates exactly how Claude/ChatGPT sees you |
| Static checklists | Dynamic AI-driven gap analysis |

---

## Features

- ✅ **Full SEO audit** — meta tags, headings, schema markup, image alt text, internal linking, canonical tags, Open Graph
- ✅ **AEO-specific analysis** — Q&A structure, FAQ/Article schema, E-E-A-T authority signals, entity clarity, content density
- ✅ **AI Perception Engine** — simulates how an LLM would describe your brand using *only* your content
- ✅ **Information Gap Detection** — finds what AI engines DON'T know about you
- ✅ **Common Questions Simulation** — tests AI confidence for 5 user queries about your brand
- ✅ **Quantified scores** — SEO score (0–100), AEO score (0–100), Overall Visibility Score
- ✅ **Prioritized recommendations** — ranked HIGH/MED/LOW by impact
- ✅ **Markdown reports** — shareable, client-ready reports saved to `reports/`
- ✅ **Beautiful console output** — color-coded, structured display via Rich

---

## Quick Start

```bash
# Clone the repo
git clone https://github.com/tarunkarnati/aeoscope.git
cd aeoscope

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env → add: ANTHROPIC_API_KEY=your-key-here

# Run your first audit
python main.py --url https://example.com --brand "Example Co"
```

**No API key? No problem:**
```bash
python main.py --url https://example.com --brand "Example Co" --no-ai
```
The `--no-ai` flag runs the full SEO + AEO analysis without calling the Claude API.

---

## Usage

```
python main.py --url URL --brand "BRAND NAME" [options]

Required:
  --url URL          Website URL to audit
  --brand NAME       Brand name

Options:
  --output DIR       Output directory for reports (default: reports/)
  --no-ai            Skip Claude API calls (faster, no key needed)
  --json             Also save raw JSON report
  --verbose          Show debug output
```

**Examples:**
```bash
# Full audit with AI perception
python main.py --url https://mybakery.com --brand "My Bakery"

# SEO + AEO only (no API key needed)
python main.py --url https://mybakery.com --brand "My Bakery" --no-ai

# Save both Markdown and JSON reports
python main.py --url https://mybakery.com --brand "My Bakery" --json
```

---

## Sample Output

```
╭──────────────────────────────────────────────────────╮
│  🔍 AEOscope — AI Search Visibility Auditor          │
│  My Bakery                                            │
│  https://mybakery.com                                 │
│  Audited: 2026-05-27                                  │
╰──────────────────────────────────────────────────────╯

  OVERALL VISIBILITY SCORE
  62/100  ████████████░░░░░░░░  Needs Improvement

  SEO Score: 71/100   AEO Score: 55/100

SEO Analysis — Score: 71/100
┌─────────────────────────────────────────────────────────┐
│ ✓  Page Title          Title present and well-sized     │
│ ✓  Meta Description    Description present              │
│ ⚠  Heading Hierarchy   Multiple H1 tags detected (2)   │
│ ✗  Schema Markup       No JSON-LD schema found          │
│ ✓  Internal Linking    12 internal links found          │
└─────────────────────────────────────────────────────────┘

🤖 How AI Sees You
╭──────────────────────────────────────────────────────╮
│ Based on this website content alone, My Bakery       │
│ appears to be a small artisan bakery. However, its   │
│ specific location, founding story, and specialty     │
│ offerings are not clearly stated...                  │
╰──────────────────────────────────────────────────────╯

📋 Top Recommendations
  1. 🔴 [HIGH] Add FAQPage JSON-LD schema markup
  2. 🔴 [HIGH] Add a clear "My Bakery is a..." statement
  3. 🔴 [HIGH] Add FAQ section with common questions
  4. 🟡 [MED]  Consolidate to a single H1 tag
  5. 🟡 [MED]  Add author/date and contact information

✓ Report saved to: reports/my_bakery_2026-05-27.md
```

See [`examples/sample_report.md`](examples/sample_report.md) for a full generated report.

---

## How It Works

```
Input: URL + Brand Name
         │
         ▼
    1. SCRAPE ──────────────────────────────────────────────
       Fetch HTML → Parse with BeautifulSoup
       Extract: meta tags, headings, schema, links, images, content
         │
         ▼
    2. SEO ANALYSIS ────────────────────────────────────────
       8 rule-based checks: title, description, headings,
       alt text, canonical, Open Graph, internal links, schema
       → SEO Score (0-100)
         │
         ▼
    3. AEO ANALYSIS ────────────────────────────────────────
       8 AI-readiness checks: Q&A structure, FAQ schema,
       E-E-A-T signals, entity clarity, content density,
       freshness, About/Contact pages, structured formatting
       → AEO Score (0-100)
         │
         ▼
    4. AI PERCEPTION ENGINE ────────────────────────────────
       Feed website content → Claude API (claude-sonnet-4-6)
       Ask Claude (using ONLY the content, no training data):
         • "Describe this brand" → 3-paragraph AI description
         • "What's missing?" → 5 information gaps
         • "What would users ask?" → 5 Q&A confidence scores
         │
         ▼
    5. SCORE + REPORT ──────────────────────────────────────
       Visibility Score = SEO×40% + AEO×60%
       → Console report (Rich) + Markdown file
```

### Why Claude Only Uses Your Content

The key insight of AEOscope's AI Perception Engine is the prompt constraint:

> *"Based ONLY on the following website content... Do NOT use any knowledge from your training data about this company."*

This simulates what actually happens when an AI assistant has limited context about a brand — exactly the scenario that matters for AEO. If Claude can't describe your brand well from your content alone, neither can ChatGPT when a user asks about you.

---

## Scoring Methodology

### SEO Score (40% of Visibility)
| Signal | Weight |
|--------|--------|
| Title tag (present + optimal length) | 15 |
| Meta description (present + optimal length) | 15 |
| Heading hierarchy (single H1, no skipped levels) | 15 |
| Schema markup (any JSON-LD present) | 15 |
| Internal linking (10+ links) | 15 |
| Open Graph tags (title + description + image) | 10 |
| Image alt text (80%+ coverage) | 10 |
| Canonical tag | 5 |

### AEO Score (60% of Visibility)
| Signal | Weight |
|--------|--------|
| Q&A content structure (questions in content) | 15 |
| AEO schema (FAQPage/Article/HowTo) | 15 |
| Entity clarity (brand defined in first 100 words) | 15 |
| Structured content (lists, tables, headers) | 15 |
| Authority signals (author, dates, contact) | 10 |
| Content density (500+ words) | 10 |
| About & Contact pages linked | 10 |
| Content freshness (dateModified) | 10 |

**Score formula:** Good = full weight · Warning = 50% weight · Bad = 0 weight

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| HTTP | `requests` |
| HTML Parsing | `beautifulsoup4` + `lxml` |
| AI API | `anthropic` (official SDK) |
| Console UI | `rich` |
| CLI | `argparse` (stdlib) |
| Env vars | `python-dotenv` |

**AI Model:** `claude-sonnet-4-6` — fast, capable, cost-effective for content analysis.

---

## Running Tests

```bash
python tests/test_smoke.py
```

All 16 smoke tests cover imports, data extraction, scoring logic, and report generation without making real HTTP or API calls.

---

## Project Structure

```
aeoscope/
├── main.py                    # CLI entry point
├── requirements.txt           # Python dependencies
├── .env.example               # API key template
├── aeoscope/
│   ├── scraper.py             # HTTP fetch + HTML parsing
│   ├── seo_analyzer.py        # Traditional SEO checks
│   ├── aeo_analyzer.py        # AEO-specific checks
│   ├── ai_perception.py       # Claude API integration
│   ├── scoring.py             # Score calculation
│   ├── report_generator.py    # Console + Markdown output
│   └── utils.py               # Helpers
├── reports/                   # Generated audit reports
├── tests/
│   └── test_smoke.py          # Smoke tests
└── examples/
    └── sample_report.md       # Pre-generated example
```

---

## Stretch Features (Roadmap)

- [ ] Multi-page crawl (homepage + 5 most-linked pages)
- [ ] Competitor comparison (`--compete competitor.com`)
- [ ] Multi-AI comparison (OpenAI, Gemini, Perplexity)
- [ ] Streamlit web UI
- [ ] Historical tracking with SQLite
- [ ] PDF export

---

## Author

**Tarun Karnati** — IT Solutions student at Humber College  
Built for research into the intersection of LLM capabilities and search engine optimization.

[LinkedIn](https://linkedin.com/in/tarunkarnati) · [GitHub](https://github.com/tarunkarnati)

---

*AEOscope v1.0 — See your brand through the eyes of AI.*
