# Build Plan: Natural Language Financial Query Assistant
## Prototype Scope & Timeline

---

## What You're Building

A working Streamlit app where a user types a plain English financial question, the app translates it to SQL, runs it against a mock financial database, and returns the answer as a table + plain English summary.

This is NOT a production system. It's a **demo-able prototype** that proves the concept and shows DualEntry you can think product + ship code.

---

## Tech Stack

| Component | Tool | Why |
|---|---|---|
| Frontend | **Streamlit** | Fast to build, clean UI, perfect for demos |
| LLM | **OpenAI GPT-4o API** (or Claude API) | Best SQL generation accuracy out of the box |
| Database | **SQLite** | Zero setup, runs locally, good enough for mock data |
| Language | **Python** | Your strongest language, matches your resume |
| Data | **Mock financial dataset** (you create this) | Realistic GL, AP, AR, transactions |

**Why not reuse your Llama-2 fine-tuned model?**
You can mention it in the README as a cost-optimization path, but for the prototype demo, use GPT-4o or Claude — the accuracy will be significantly better out of the box, and the point is to show the *product thinking*, not the model training.

---

## Mock Database Schema

Create a SQLite database with these tables (keep it simple but realistic):

### `chart_of_accounts`
| Column | Type | Example |
|---|---|---|
| account_id | INT | 1001 |
| account_name | TEXT | "Office Supplies" |
| account_type | TEXT | "Expense" |
| entity | TEXT | "US Operations" |

### `transactions`
| Column | Type | Example |
|---|---|---|
| txn_id | INT | 50001 |
| date | DATE | 2025-11-15 |
| account_id | INT | 1001 |
| vendor | TEXT | "Staples" |
| amount | DECIMAL | 2450.00 |
| currency | TEXT | "USD" |
| entity | TEXT | "US Operations" |
| approved | BOOLEAN | True |
| approved_at | DATETIME | 2025-11-16 10:30:00 |
| description | TEXT | "Q4 office supplies order" |

### `vendors`
| Column | Type | Example |
|---|---|---|
| vendor_id | INT | 301 |
| vendor_name | TEXT | "Staples" |
| category | TEXT | "Office Supplies" |
| total_spend_ytd | DECIMAL | 18500.00 |

### `entities`
| Column | Type | Example |
|---|---|---|
| entity_id | INT | 1 |
| entity_name | TEXT | "US Operations" |
| currency | TEXT | "USD" |
| country | TEXT | "United States" |

**Seed data:** Generate ~500-1000 transactions across 3 entities, 20+ accounts, 15+ vendors, spanning 6 months. Use a Python script to generate this so it's reproducible.

---

## App Flow

```
User types question
       ↓
System prompt + schema → LLM
       ↓
LLM generates SQL query
       ↓
SQL runs against SQLite
       ↓
Results formatted as:
  - Data table
  - Plain English summary (LLM generates this from the results)
       ↓
User can ask a follow-up question (context preserved)
```

---

## Features to Build (in order)

### Day 1: Foundation (4-5 hours)
- [ ] Create the SQLite database + seed data script
- [ ] Write the system prompt that includes the schema and instructs the LLM to generate valid SQL
- [ ] Build the basic query pipeline: user input → LLM → SQL → execute → return results
- [ ] Test with 10+ sample questions to validate accuracy

### Day 2: UI + Polish (4-5 hours)
- [ ] Build the Streamlit UI with:
  - Clean query input bar at the top
  - Results displayed as a formatted table
  - Plain English summary below the table
  - The generated SQL shown in a collapsible "Show SQL" section (for transparency)
- [ ] Add follow-up question support (maintain conversation context)
- [ ] Add 5-6 suggested questions as clickable chips (e.g., "Top 5 vendors by spend this quarter")
- [ ] Error handling — graceful messages when the query fails or is ambiguous

### Day 3: Demo Prep (2-3 hours)
- [ ] Write a README with:
  - What this is and why it matters for DualEntry
  - How to run it locally
  - Screenshots
  - Link to the product brief
- [ ] Record a 2-minute Loom demo walking through 3-4 queries
- [ ] Polish the UI — add a DualEntry-inspired color scheme (dark purple/blue gradients from their site)
- [ ] Test edge cases: ambiguous questions, multi-entity queries, date ranges, aggregations

---

## Sample Queries to Demo

These are the questions you'll type during your demo. Pick ones that show range:

1. **Simple lookup:** "What were our total expenses last month?"
2. **Filtering:** "Show me all transactions over $5,000 that weren't approved within 24 hours"
3. **Aggregation:** "What are the top 5 expense categories this quarter?"
4. **Cross-entity:** "Compare total spend between US Operations and EU Operations for Q4"
5. **Vendor analysis:** "Which vendors had the biggest spend increase month-over-month?"
6. **Follow-up:** "Now break that down by entity"

---

## System Prompt (Starting Point)

```
You are a financial data assistant for an AI-native ERP platform.
You help finance teams query their accounting data using natural language.

You have access to a SQLite database with the following schema:

[INSERT SCHEMA HERE]

Rules:
- Generate valid SQLite SQL only
- Never modify data (SELECT only)
- If the question is ambiguous, ask a clarifying question instead of guessing
- After the query runs, summarize the results in 1-2 plain English sentences
- Use proper date handling for SQLite
- Always respect entity-level filtering if the user specifies an entity
```

---

## What This Demonstrates to DualEntry

| What they see | What it signals |
|---|---|
| A working prototype | "This person ships, not just talks" |
| Product brief alongside code | "This person thinks like a PM and builds like an engineer" |
| Mock data that mirrors real accounting schemas | "This person understands our domain" |
| Clean UI with suggested queries | "This person thinks about UX" |
| Follow-up questions with context | "This person thinks about user workflows, not just features" |
| README + Loom demo | "This person knows how to communicate and sell an idea" |

---

## Timeline

| Day | Hours | Deliverable |
|---|---|---|
| Day 1 | 4-5 hrs | Working backend: database + query pipeline |
| Day 2 | 4-5 hrs | Streamlit UI + follow-ups + suggested queries |
| Day 3 | 2-3 hrs | README, Loom demo, polish |
| **Total** | **~12 hrs** | **Full prototype + product brief + demo video** |

---

## How to Use This in Your Application

1. **Resume:** Add a line under Projects — "Built a natural language financial query assistant prototype for AI-native ERP platforms using Python, OpenAI API, and Streamlit"
2. **Cover message:** "I was so excited about DualEntry's Accounting Intelligence vision that I built a prototype of what I think the next feature should be — a natural language query interface for financial data. Here's the demo: [Loom link]"
3. **Interview:** Pull it up live. Type a question. Watch their reaction.

---

*This plan assumes you have Python, pip, and an OpenAI/Anthropic API key ready to go.*
