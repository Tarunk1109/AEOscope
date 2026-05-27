# AEOscope

> **See your brand through the eyes of AI.**

A Python-based command-line tool that audits a website for both traditional SEO and modern Answer Engine Optimization (AEO), then uses the Claude API to simulate how AI search engines (ChatGPT, Gemini, Perplexity, Claude) perceive and would describe the brand based on its public content. Outputs a clean, actionable report with a quantified visibility score and prioritized recommendations.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Why This Project Matters](#2-why-this-project-matters)
3. [Target User & Use Case](#3-target-user--use-case)
4. [Core Features (MVP)](#4-core-features-mvp)
5. [Stretch Features (Phase 2)](#5-stretch-features-phase-2)
6. [Tech Stack](#6-tech-stack)
7. [Project Structure](#7-project-structure)
8. [Detailed Module Specifications](#8-detailed-module-specifications)
9. [Build Order (Step-by-Step)](#9-build-order-step-by-step)
10. [Sample Run & Expected Output](#10-sample-run--expected-output)
11. [Setup Instructions](#11-setup-instructions)
12. [GitHub README Structure](#12-github-readme-structure)
13. [Acceptance Criteria](#13-acceptance-criteria)
14. [Interview Talking Points](#14-interview-talking-points)

---

## 1. Project Overview

**AEOscope** is a CLI tool that takes a website URL and brand name as input and produces a comprehensive audit covering:

- **Traditional SEO signals** — meta tags, headings, internal linking, image alt text, structured data
- **AEO signals** — Q&A structure, FAQ schema, authority indicators, entity clarity, factual content density
- **AI Perception Analysis** — uses the Claude API to simulate how a large language model would describe the brand when given only this website's content as input
- **Information Gap Detection** — identifies what an AI would NOT know about the brand because it's missing from the site
- **Prioritized Recommendations** — concrete fixes ranked by impact

The output is both a beautifully formatted console summary (using the Rich library) and a saved Markdown report ready to share with a client.

---

## 2. Why This Project Matters

Traditional SEO tools (Ahrefs, SEMrush, Screaming Frog) optimize for Google's ranking algorithm. But in 2026, search has fundamentally changed: people increasingly get answers from ChatGPT, Gemini, Perplexity, and Claude — not blue links. **AEOscope is designed for this new reality.**

It demonstrates technical command of both worlds:
- The mechanics of how search engines crawl and parse web content
- The mechanics of how LLMs consume, summarize, and cite web content

This is exactly the convergence Shahdad's research project targets.

---

## 3. Target User & Use Case

**Primary user:** A website owner, marketer, or SEO consultant who wants to understand and improve how their brand appears in AI-generated answers.

**Example workflow:**
1. User runs: `python main.py --url https://example.com --brand "Example Co"`
2. Tool scrapes the homepage and key pages
3. Tool runs SEO + AEO analysis
4. Tool calls Claude API to simulate AI perception
5. Tool generates a Markdown report saved to `reports/example_co_2026-05-26.md`
6. User reads the report and implements the top 5 recommendations

---

## 4. Core Features (MVP)

These MUST be built tonight:

| # | Feature | Why It Matters |
|---|---------|----------------|
| 1 | URL fetch & HTML parse | Foundation for everything else |
| 2 | Meta tag extraction (title, description, OG tags) | Core SEO signals |
| 3 | Heading hierarchy analysis (H1–H6) | On-page SEO + AEO content structure |
| 4 | Schema markup detection (JSON-LD) | Critical for AI understanding |
| 5 | FAQ / Q&A pattern detection | Core AEO signal |
| 6 | Image alt-text coverage | Accessibility + SEO |
| 7 | Internal vs external link analysis | Site structure signal |
| 8 | SEO score (0–100) with breakdown | Quantified output |
| 9 | AEO score (0–100) with breakdown | Quantified output |
| 10 | Claude API "AI perception" simulation | The killer differentiator |
| 11 | Prioritized recommendations list | Actionable output |
| 12 | Markdown report generation | Shareable deliverable |
| 13 | Rich console output | Professional presentation |

---

## 5. Stretch Features (Phase 2)

Only if Phase 1 is complete and time allows:

- Multi-page crawl (homepage + 5 most-linked internal pages)
- Competitor comparison (`--compete competitor.com`)
- Streamlit web UI wrapper
- Multi-AI comparison (also query OpenAI/Gemini if keys provided)
- Historical tracking (SQLite store of past audits)
- Export to PDF

---

## 6. Tech Stack

| Layer | Library / Tool | Why |
|-------|---------------|-----|
| Language | Python 3.10+ | Tarun's strongest language |
| HTTP | `requests` | Simple, reliable |
| HTML parsing | `beautifulsoup4` + `lxml` | Industry standard |
| AI API | `anthropic` (official SDK) | Demonstrates Claude API skill |
| CLI formatting | `rich` | Beautiful console output |
| CLI args | `argparse` (stdlib) | No extra dependency |
| Env vars | `python-dotenv` | API key management |
| Validation | `pydantic` (optional) | Clean data models |

**Model to use:** `claude-sonnet-4-6` (fast, capable, cost-effective for this use case).

---

## 7. Project Structure

```
aeoscope/
├── README.md                      # Public-facing project doc
├── requirements.txt               # Python dependencies
├── .env.example                   # Template for API key config
├── .gitignore                     # Excludes .env, __pycache__, reports/
├── main.py                        # CLI entry point
├── aeoscope/
│   ├── __init__.py
│   ├── scraper.py                 # Fetches and parses HTML
│   ├── seo_analyzer.py            # Traditional SEO checks
│   ├── aeo_analyzer.py            # AEO-specific checks
│   ├── ai_perception.py           # Claude API integration
│   ├── report_generator.py        # Markdown + console output
│   ├── scoring.py                 # Score calculation logic
│   └── utils.py                   # Helpers (logging, validation)
├── reports/
│   └── .gitkeep                   # Output directory
├── tests/
│   └── test_smoke.py              # Basic smoke tests
└── examples/
    └── sample_report.md           # Pre-generated example
```

---

## 8. Detailed Module Specifications

### 8.1 `scraper.py`

**Responsibility:** Fetch a URL and extract all relevant signals into a structured dict.

**Functions:**

```python
def fetch_url(url: str, timeout: int = 10) -> str:
    """Fetch HTML content. Handles redirects, sets User-Agent, raises on 4xx/5xx."""

def parse_html(html: str) -> BeautifulSoup:
    """Return a parsed BeautifulSoup object using lxml."""

def extract_meta_tags(soup: BeautifulSoup) -> dict:
    """
    Return: {
        'title': str | None,
        'description': str | None,
        'keywords': str | None,
        'canonical': str | None,
        'robots': str | None,
        'og': {'title': str, 'description': str, 'image': str, ...},
        'twitter': {...}
    }
    """

def extract_headings(soup: BeautifulSoup) -> dict:
    """
    Return: {
        'h1': [list of h1 texts],
        'h2': [...],
        ...,
        'counts': {'h1': 1, 'h2': 4, ...}
    }
    """

def extract_schema_markup(soup: BeautifulSoup) -> list[dict]:
    """Parse all <script type='application/ld+json'> blocks. Return list of parsed JSON objects."""

def extract_main_content(soup: BeautifulSoup) -> str:
    """Strip nav/footer/script tags, return main text content. Used for AI perception input."""

def extract_links(soup: BeautifulSoup, base_url: str) -> dict:
    """
    Return: {
        'internal': [list of internal URLs],
        'external': [list of external URLs],
        'internal_count': int,
        'external_count': int
    }
    """

def extract_images(soup: BeautifulSoup) -> dict:
    """
    Return: {
        'total': int,
        'with_alt': int,
        'without_alt': int,
        'alt_coverage_pct': float
    }
    """

def scrape_site(url: str) -> dict:
    """Orchestrator. Returns full scrape payload combining all extractors."""
```

**Important:** Set a polite User-Agent (`AEOscope/1.0 (+research-tool)`) and respect a 10-second timeout.

---

### 8.2 `seo_analyzer.py`

**Responsibility:** Apply rules to scraped data and produce SEO findings.

**Functions:**

```python
def analyze_title(title: str | None) -> dict:
    """
    Checks: present, length 30-60 chars optimal, brand name present.
    Returns: {'status': 'good'|'warning'|'bad', 'message': str, 'value': str}
    """

def analyze_meta_description(desc: str | None) -> dict:
    """Checks: present, length 120-160 chars optimal."""

def analyze_heading_hierarchy(headings: dict) -> dict:
    """Checks: exactly one H1, no skipped levels (H1→H3 without H2), reasonable counts."""

def analyze_image_alt(images: dict) -> dict:
    """Checks: alt-text coverage > 80%."""

def analyze_internal_linking(links: dict) -> dict:
    """Checks: at least 3 internal links, healthy internal/external ratio."""

def analyze_canonical(meta: dict) -> dict:
    """Checks: canonical tag present."""

def analyze_open_graph(meta: dict) -> dict:
    """Checks: og:title, og:description, og:image present (social/AI-share signal)."""

def run_seo_analysis(scrape_data: dict) -> dict:
    """
    Orchestrator. Returns: {
        'findings': [list of finding dicts],
        'score': int (0-100),
        'recommendations': [list of recommendation strings]
    }
    """
```

---

### 8.3 `aeo_analyzer.py`

**Responsibility:** Check signals specifically relevant to how AI engines understand and cite content.

**Functions:**

```python
def detect_qa_structure(soup, content: str) -> dict:
    """
    Detect Q&A patterns: questions ending in '?' followed by answers,
    FAQ accordions, definition-list patterns. Returns count and examples.
    """

def check_faq_schema(schema_list: list[dict]) -> dict:
    """Look for FAQPage, QAPage, HowTo, Article schema in JSON-LD."""

def analyze_authority_signals(soup, content: str) -> dict:
    """
    Check for: author bylines, publish/updated dates, 'About' page link,
    citations/external references, contact info presence.
    """

def analyze_entity_clarity(content: str, brand: str) -> dict:
    """
    How clearly is the brand defined? Checks:
    - Brand name mentioned in first 100 words
    - Clear 'we are / [Brand] is' statement
    - Entity disambiguation (industry, location, founding year)
    """

def analyze_content_density(content: str) -> dict:
    """
    Measures factual content suitability for AI extraction:
    - Word count
    - Average sentence length (shorter = more AI-citable)
    - Presence of lists, tables (structured = better for AI)
    """

def analyze_freshness(soup, schema_list: list[dict]) -> dict:
    """Detect last-updated date from schema or visible elements."""

def run_aeo_analysis(scrape_data: dict, brand: str) -> dict:
    """
    Orchestrator. Returns: {
        'findings': [list],
        'score': int (0-100),
        'recommendations': [list]
    }
    """
```

---

### 8.4 `ai_perception.py`

**Responsibility:** The killer feature. Uses Claude API to simulate how an LLM would describe the brand using only the site's content.

**Functions:**

```python
def get_anthropic_client() -> Anthropic:
    """Load API key from env, return configured client."""

def simulate_ai_description(brand: str, url: str, content: str) -> str:
    """
    Prompt Claude with:
    'Based ONLY on the following website content, write a 3-paragraph
    description of [brand] as if answering a user who asked
    "What is [brand]?" — include what the company does, who it serves,
    and what makes it credible. If information is missing, explicitly
    note the gaps.'
    
    Returns Claude's response as a string.
    """

def detect_information_gaps(brand: str, content: str) -> list[str]:
    """
    Prompt Claude with:
    'Based on this content for [brand], list the top 5 critical pieces
    of information that are MISSING that an AI assistant would need to
    accurately answer questions about this company. Return as JSON array
    of strings.'
    
    Returns a list of gap descriptions.
    """

def simulate_common_questions(brand: str, content: str) -> list[dict]:
    """
    Prompt Claude:
    'Given this content for [brand], generate 5 common questions a user
    might ask an AI assistant about this company, and how confidently
    you could answer each based ONLY on this content (high/medium/low).
    Return as JSON.'
    
    Returns: [{'question': str, 'confidence': str, 'reason': str}, ...]
    """

def run_ai_perception(brand: str, url: str, content: str) -> dict:
    """
    Orchestrator. Returns: {
        'ai_description': str,
        'information_gaps': [list of strings],
        'common_questions': [list of dicts],
        'tokens_used': int (from API response metadata)
    }
    """
```

**Prompt design principle:** Each prompt explicitly tells Claude to use ONLY the provided content — this is critical because we want to simulate what an LLM would actually do with limited context, not what it might know from training data.

**Content truncation:** If page content exceeds ~30,000 characters, truncate to the first 30,000 chars and log a warning. (Most homepages will be far smaller.)

---

### 8.5 `scoring.py`

**Responsibility:** Combine findings into 0–100 scores.

**Functions:**

```python
def calculate_seo_score(findings: list[dict]) -> int:
    """
    Each finding has a status ('good'|'warning'|'bad') and weight.
    Score = sum(weight if good, weight*0.5 if warning, 0 if bad) / total_weight * 100
    """

def calculate_aeo_score(findings: list[dict]) -> int:
    """Same logic, different findings."""

def calculate_visibility_score(seo: int, aeo: int) -> int:
    """Weighted average: 40% SEO, 60% AEO (AEO is the focus of this tool)."""
```

**Weights to use:**

SEO findings:
- Title present + good length: 15
- Meta description present + good length: 15
- Single H1, proper hierarchy: 15
- Alt text coverage >80%: 10
- Canonical tag present: 5
- Open Graph tags present: 10
- Healthy internal linking: 15
- Schema markup present: 15

AEO findings:
- Q&A content structure detected: 15
- FAQ/HowTo/Article schema present: 15
- Author/byline + dates present: 10
- Clear entity definition in first 100 words: 15
- Content density adequate (>500 words): 10
- About/Contact pages linked: 10
- Updated within last 12 months: 10
- Structured content (lists, tables, headers): 15

---

### 8.6 `report_generator.py`

**Responsibility:** Produce console output and Markdown report.

**Functions:**

```python
def render_console_report(audit_data: dict) -> None:
    """
    Use rich.console.Console and rich.table.Table to print:
    - Header banner with brand name and URL
    - Visibility score (big, color-coded)
    - SEO score with breakdown table
    - AEO score with breakdown table
    - AI Perception section (Claude's description)
    - Information gaps (red bullet list)
    - Top 5 recommendations (numbered, color-coded by priority)
    """

def generate_markdown_report(audit_data: dict, output_path: str) -> str:
    """
    Generate a clean Markdown file with all sections.
    Returns the file path on success.
    """

def save_json_report(audit_data: dict, output_path: str) -> str:
    """Optional raw JSON output for further processing."""
```

**Markdown report sections (in order):**
1. Header: brand, URL, audit date
2. Executive Summary: overall visibility score + 2-sentence verdict
3. SEO Analysis: findings table + recommendations
4. AEO Analysis: findings table + recommendations
5. AI Perception: "How AI sees you" — Claude's generated description
6. Information Gaps: bulleted list of missing info
7. Common Questions Simulation: what users might ask vs. how well AI could answer
8. Top 10 Prioritized Recommendations
9. Methodology footer (brief explanation of how scores were computed)

---

### 8.7 `main.py`

**Responsibility:** CLI orchestration.

```python
import argparse
from aeoscope.scraper import scrape_site
from aeoscope.seo_analyzer import run_seo_analysis
from aeoscope.aeo_analyzer import run_aeo_analysis
from aeoscope.ai_perception import run_ai_perception
from aeoscope.scoring import calculate_visibility_score
from aeoscope.report_generator import render_console_report, generate_markdown_report

def main():
    parser = argparse.ArgumentParser(description="AEOscope — AI Search Visibility Auditor")
    parser.add_argument("--url", required=True, help="Website URL to audit")
    parser.add_argument("--brand", required=True, help="Brand name")
    parser.add_argument("--output", default="reports/", help="Output directory")
    parser.add_argument("--no-ai", action="store_true", help="Skip Claude API calls (faster, no key needed)")
    args = parser.parse_args()
    
    # 1. Scrape
    scrape_data = scrape_site(args.url)
    
    # 2. Analyze
    seo_results = run_seo_analysis(scrape_data)
    aeo_results = run_aeo_analysis(scrape_data, args.brand)
    
    # 3. AI Perception (optional)
    ai_results = None if args.no_ai else run_ai_perception(
        args.brand, args.url, scrape_data['main_content']
    )
    
    # 4. Combine
    audit_data = {
        'brand': args.brand,
        'url': args.url,
        'seo': seo_results,
        'aeo': aeo_results,
        'ai_perception': ai_results,
        'visibility_score': calculate_visibility_score(
            seo_results['score'], aeo_results['score']
        )
    }
    
    # 5. Output
    render_console_report(audit_data)
    report_path = generate_markdown_report(audit_data, args.output)
    print(f"\n✓ Report saved to: {report_path}")

if __name__ == "__main__":
    main()
```

---

## 9. Build Order (Step-by-Step)

Execute these in order. **Do not skip ahead** — each step depends on the last.

### Step 1: Project Scaffold (15 min)
- [ ] Create directory structure
- [ ] Initialize git repo
- [ ] Write `requirements.txt`, `.env.example`, `.gitignore`
- [ ] Create empty module files with docstrings

### Step 2: Scraper (45 min)
- [ ] Implement `fetch_url` with proper error handling
- [ ] Implement all `extract_*` functions
- [ ] Test against 2 real sites (e.g., your own GitHub Pages, a small business site)

### Step 3: SEO Analyzer (30 min)
- [ ] Implement all `analyze_*` functions
- [ ] Implement `run_seo_analysis` orchestrator
- [ ] Verify output structure

### Step 4: AEO Analyzer (45 min)
- [ ] Implement Q&A detection (regex + heuristics)
- [ ] Implement schema-type checking
- [ ] Implement entity-clarity check
- [ ] Implement `run_aeo_analysis` orchestrator

### Step 5: Scoring (15 min)
- [ ] Implement score functions with weights from spec
- [ ] Test that scores fall in 0–100 range

### Step 6: AI Perception (45 min) ⭐ Critical
- [ ] Set up Anthropic SDK client
- [ ] Write the three prompts carefully
- [ ] Implement JSON parsing for structured outputs
- [ ] Handle API errors gracefully (fall back to "AI analysis unavailable")
- [ ] Test with a real site

### Step 7: Report Generator (45 min)
- [ ] Console output with Rich
- [ ] Markdown report template
- [ ] Save to `reports/` with timestamped filename

### Step 8: Main CLI (15 min)
- [ ] Wire everything in `main.py`
- [ ] Test end-to-end with a real site

### Step 9: README & Polish (30 min)
- [ ] Write a strong README (see structure below)
- [ ] Generate one sample report to commit to `examples/`
- [ ] Add screenshots/asciicast to README
- [ ] Push to GitHub

**Total estimated time: ~5 hours.** Tight but doable.

---

## 10. Sample Run & Expected Output

### Command:
```bash
python main.py --url https://example-bakery.com --brand "Example Bakery"
```

### Console Output (abbreviated):
```
╔══════════════════════════════════════════════════════════════════╗
║                          AEOscope                                ║
║       AI Search Visibility Audit — Example Bakery                ║
║       URL: https://example-bakery.com                            ║
║       Date: 2026-05-26                                           ║
╚══════════════════════════════════════════════════════════════════╝

  OVERALL VISIBILITY SCORE:  62/100   ⚠  Needs Improvement

┌─ SEO Analysis ─────────────────────────────  Score: 71/100 ──┐
│  ✓  Title tag present and well-sized                         │
│  ✓  Meta description present                                 │
│  ⚠  Multiple H1 tags detected (2)                            │
│  ✗  No schema markup found                                   │
│  ✓  Internal linking healthy (12 internal links)             │
└──────────────────────────────────────────────────────────────┘

┌─ AEO Analysis ─────────────────────────────  Score: 55/100 ──┐
│  ✗  No FAQ or Q&A structure detected                         │
│  ✗  No author or last-updated info                           │
│  ⚠  Brand entity unclear in first 100 words                  │
│  ✓  Content density adequate (847 words)                     │
└──────────────────────────────────────────────────────────────┘

┌─ How AI Sees You ────────────────────────────────────────────┐
│  Based on the site content alone, Example Bakery appears     │
│  to be a small bakery, though its location, specialties,     │
│  and history are not clearly stated. The site mentions       │
│  "fresh bread daily" but does not specify what types...      │
└──────────────────────────────────────────────────────────────┘

┌─ Top 5 Recommendations ──────────────────────────────────────┐
│  1. [HIGH] Add LocalBusiness + FAQPage schema markup         │
│  2. [HIGH] Add an "About" section clearly stating who you    │
│     are, where you're located, and what you specialize in    │
│  3. [HIGH] Add author bylines and "last updated" dates       │
│  4. [MED]  Consolidate to a single H1 tag                    │
│  5. [MED]  Add FAQ section answering common questions        │
└──────────────────────────────────────────────────────────────┘

✓ Report saved to: reports/example_bakery_2026-05-26.md
```

---

## 11. Setup Instructions

### Prerequisites
- Python 3.10 or higher
- An Anthropic API key (get one at https://console.anthropic.com)

### Installation

```bash
# Clone the repo
git clone https://github.com/<your-username>/aeoscope.git
cd aeoscope

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up API key
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your-key-here
```

### `requirements.txt` content:
```
requests>=2.31.0
beautifulsoup4>=4.12.0
lxml>=4.9.0
anthropic>=0.40.0
python-dotenv>=1.0.0
rich>=13.7.0
```

### `.env.example` content:
```
ANTHROPIC_API_KEY=sk-ant-...
```

### `.gitignore` content:
```
.env
__pycache__/
*.pyc
venv/
reports/*.md
reports/*.json
!reports/.gitkeep
.DS_Store
.vscode/
.idea/
```

---

## 12. GitHub README Structure

Your repo README is the first thing Shahdad will see. Make it count.

```markdown
# AEOscope 🔍

> See your brand through the eyes of AI.

AEOscope audits any website for both traditional SEO and modern Answer Engine
Optimization (AEO), then uses the Claude API to simulate how AI search engines
(ChatGPT, Gemini, Perplexity, Claude) perceive the brand based on its content.

## Why AEOscope?

Search has changed. People increasingly get answers from AI assistants rather
than blue links. Traditional SEO tools optimize for Google's ranking algorithm
— but how do you optimize for ChatGPT? AEOscope answers that question.

## Features

- ✅ Full SEO audit (meta tags, headings, schema, links, alt text)
- ✅ AEO-specific analysis (Q&A structure, entity clarity, authority signals)
- ✅ AI Perception Engine — simulates how an LLM would describe your brand
- ✅ Information Gap Detection — finds what AI doesn't know about you
- ✅ Prioritized recommendations with impact ranking
- ✅ Markdown reports + beautiful console output

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env  # add your Anthropic API key
python main.py --url https://yoursite.com --brand "Your Brand"
```

## Example Output

See [examples/sample_report.md](examples/sample_report.md) for a full audit.

## How It Works

1. **Scrape** the target URL and extract structured signals
2. **Analyze** with rule-based SEO and AEO checks
3. **Simulate** AI perception using the Claude API on the actual content
4. **Score** and **recommend** specific, ranked improvements

## Tech Stack

Python · BeautifulSoup · Anthropic Claude API · Rich

## Author

Built by Tarun Karnati — IT Solutions student at Humber College.
Connect: [LinkedIn](#) · [GitHub](#)
```

---

## 13. Acceptance Criteria

The project is considered complete when **all** of these are true:

- [ ] `python main.py --url <any-url> --brand "<any-brand>"` runs without crashing
- [ ] The tool handles common errors gracefully (404, timeout, malformed HTML, no API key)
- [ ] SEO score and AEO score both display, with breakdowns
- [ ] AI Perception section shows real Claude API output, not a placeholder
- [ ] At least 5 specific, actionable recommendations appear in output
- [ ] Markdown report is saved to `reports/` and is readable in any Markdown viewer
- [ ] README is complete with description, install steps, and sample output
- [ ] Code is committed to a public GitHub repo
- [ ] At least one sample report exists in `examples/` (generated from a real site)
- [ ] `.env` is in `.gitignore` (no API key leaked)

---

## 14. Interview Talking Points

When Shahdad asks about this project, hit these points:

1. **"I built AEOscope to bridge the SEO/AEO gap."**
   Frame it as filling the void that traditional tools leave.

2. **"The killer feature is the AI Perception Engine."**
   Walk through how you feed only the site's content to Claude and ask it
   to describe the brand. This simulates exactly what happens when an AI
   has no prior knowledge of a brand — which is the AEO problem.

3. **"I learned that AI sees structure, not just keywords."**
   Talk about why FAQ schema, clear entity definitions, and Q&A content
   matter more for AEO than keyword density.

4. **"The hardest part was prompt design."**
   Discuss how you specifically instructed Claude to use ONLY the provided
   content, not its training knowledge. This is a real prompt engineering
   insight.

5. **"Show, don't tell."**
   Have the tool ready to demo. Bring your laptop. Run it live against
   Shahdad's website or his client's website during the interview.

6. **"Here's what I'd build next."**
   Mention Phase 2 features (multi-AI comparison, competitor analysis,
   web UI) to show product thinking.

---

## Final Notes for Claude Code

- **Code quality:** Write clean, typed (where reasonable), well-commented Python. Use docstrings on every function.
- **Error handling:** Wrap all external I/O (HTTP, API calls) in try/except. Never let an unhandled exception crash the tool.
- **No premature optimization:** This is a tool, not a service. Keep it simple.
- **Test as you go:** After each module, write a tiny smoke test in `tests/test_smoke.py`.
- **Commit frequently:** Aim for one commit per completed module with clear messages.

Build it well. This is going on a resume that's going to land an internship.
