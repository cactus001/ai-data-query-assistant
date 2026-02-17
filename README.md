# DualEntry Financial Query Assistant

A natural language interface for querying financial data — built as a product prototype for [DualEntry's](https://www.dualentry.com/) Accounting Intelligence platform.

## The Problem

Finance teams manage complex, multi-entity financial data. When a CFO needs a quick answer — "What were our top expense categories last quarter?" — they either build a manual report, ask an analyst, or export to Excel. All of these are slow.

## The Solution

A conversational query bar where any finance user types a plain English question and gets an instant, accurate answer from their accounting data. No SQL knowledge required.

## How It Works

```
User types a question in plain English
        ↓
LLM translates the question to SQL
        ↓
SQL executes against the financial database
        ↓
Results displayed as a table + plain English summary
        ↓
User can ask follow-up questions (context preserved)
```

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Seed the database (800 mock transactions)

```bash
python seed_database.py
```

### 3. Run the app

```bash
streamlit run app.py
```

### 4. Get a free Gemini API key

Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey), sign in with your Google account, and create a key. It's free — 15 requests/min, 1M tokens/day.

### 5. Paste your key in the sidebar and start asking questions.

## Sample Questions

- "What were our top 5 expense categories last quarter?"
- "Show me all unapproved transactions over $5,000"
- "Compare total spend across all entities for Q4 2025"
- "Which vendors had the highest total spend?"
- "What was our total monthly spend from July to January?"
- Follow-up: "Now break that down by entity"

## Mock Database

- **800 transactions** across 3 entities (US, EU, UK)
- **20 vendors** (AWS, Deloitte, Google Ads, Salesforce, etc.)
- **10 expense categories** + revenue, asset, and liability accounts
- **Date range:** July 2025 – January 2026
- ~15% unapproved transactions with varying approval delays

## Tech Stack

- **Python** — core language
- **Streamlit** — UI framework
- **SQLite** — local database
- **Google Gemini 2.0 Flash** (free tier) — natural language to SQL translation + result summarization

## Why This Matters for DualEntry

DualEntry's brand is "AI-native ERP." They've shipped OCR reading, auto bank matching, AI report builder, and AI suggestions. This prototype demonstrates the next logical step: making the AI layer **conversational**. It turns every finance user into a power user without requiring SQL knowledge or pre-built reports.

See the full [Product Brief](product-brief.md) for the strategic rationale, success metrics, and competitive analysis.

## Project Structure

```
├── app.py                 # Streamlit UI
├── query_engine.py        # LLM query pipeline
├── seed_database.py       # Database creation + mock data
├── financial_data.db      # SQLite database (generated)
├── requirements.txt       # Python dependencies
├── product-brief.md       # Product brief
├── build-plan.md          # Build plan
└── README.md
```

---

*Built by Namratha Shivani Nuthi — February 2026*
