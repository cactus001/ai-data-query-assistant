"""
Query engine: Translates natural language questions into SQL,
executes against the financial database, and summarizes results.
Uses OpenRouter API with cost-controlled provider routing.
"""

import sqlite3
import os
import logging
from dotenv import load_dotenv
from openai import OpenAI

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("query_engine")

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

DB_PATH = os.path.join(os.path.dirname(__file__), "financial_data.db")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

SCHEMA_DESCRIPTION = """
You have access to a SQLite database with the following schema:

TABLE: regions
- region_id (INTEGER, PRIMARY KEY)
- region_name (TEXT) — e.g., "US Operations", "EU Operations", "UK Operations"
- currency (TEXT) — e.g., "USD", "EUR", "GBP"
- country (TEXT)

TABLE: categories
- category_id (INTEGER, PRIMARY KEY)
- category_name (TEXT) — e.g., "Office Supplies", "Software Subscriptions", "Payroll", "Marketing & Advertising"
- category_type (TEXT) — one of: "Expense", "Revenue", "Asset", "Liability"

TABLE: merchants
- merchant_id (INTEGER, PRIMARY KEY)
- merchant_name (TEXT) — e.g., "AWS", "Deloitte", "Google Ads", "ADP Payroll"
- category (TEXT) — e.g., "Software Subscriptions", "Professional Services"

TABLE: transactions
- txn_id (INTEGER, PRIMARY KEY, AUTOINCREMENT)
- date (DATE) — format: YYYY-MM-DD, data spans July 2025 to January 2026
- category_id (INTEGER, FK → categories)
- merchant_id (INTEGER, FK → merchants)
- merchant_name (TEXT)
- amount (DECIMAL) — transaction amount
- currency (TEXT)
- region (TEXT) — matches region_name in regions table
- approved (INTEGER) — 1 = approved, 0 = not approved
- approved_at (DATETIME) — when the transaction was approved, NULL if not approved
- description (TEXT)

IMPORTANT RELATIONSHIPS:
- transactions.category_id → categories.category_id
- transactions.merchant_id → merchants.merchant_id
- transactions.region → regions.region_name
- To get category names, JOIN transactions with categories on category_id
- To get merchant details, JOIN transactions with merchants on merchant_id

DATE CONTEXT:
- Today's date is 2026-02-14
- "Last month" = January 2026
- "This quarter" = Q1 2026 (Jan-Mar), but data only goes to Jan 2026
- "Last quarter" = Q4 2025 (Oct-Dec 2025)
- Data spans from July 2025 to January 2026
"""

SQL_GENERATION_PROMPT = f"""You are a financial data assistant.
You help teams query their financial data using natural language.

{SCHEMA_DESCRIPTION}

RULES:
1. Generate ONLY valid SQLite SELECT statements. Never generate INSERT, UPDATE, DELETE, DROP, or ALTER.
2. Always use proper JOINs when you need category names or merchant details.
3. Format monetary amounts with ROUND(amount, 2).
4. When grouping, always ORDER BY the most relevant column (usually the aggregate, descending).
5. Use LIMIT when the user asks for "top N" or when results could be very large.
6. If the question is ambiguous or you cannot answer it from the available data, say so clearly instead of guessing.
7. For date filtering, use SQLite date functions. Dates are stored as YYYY-MM-DD strings.
8. When asked about "unapproved" transactions, filter where approved = 0.
9. To calculate approval delay, use julianday(approved_at) - julianday(date) to get days.

OUTPUT FORMAT:
Return ONLY the SQL query, nothing else. No markdown, no explanation, no backticks, no code fences.
If you cannot generate a valid query, return exactly: CANNOT_QUERY: <reason>
"""

SUMMARY_PROMPT = """You are a financial analyst assistant. Given a user's question and the query results,
provide a clear, concise 1-3 sentence summary in plain English.

Rules:
- Be specific with numbers — use dollar signs, commas, and round to 2 decimal places
- If the results are empty, say so clearly
- Don't explain the SQL — just summarize what the data shows
- Use a professional but conversational tone, like a finance team member briefing their VP
"""


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_client(api_key=None):
    key = api_key or OPENROUTER_API_KEY
    if not key:
        raise ValueError("No OpenRouter API key found. Set OPENROUTER_API_KEY in .env file.")
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=key,
        timeout=30.0,
    )


MODEL = "google/gemini-2.5-flash:floor"

PROVIDER_PREFERENCES = {
    "allow_fallbacks": False,
    "max_price": {
        "prompt": 0.3,
        "completion": 2.5,
    },
}


def call_llm(client, messages, max_tokens=500, temperature=0):
    """Call the LLM with cost-controlled provider routing."""
    log.info(f"Calling model: {MODEL}")
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            extra_body={"provider": PROVIDER_PREFERENCES},
        )

        if (
            response
            and response.choices
            and len(response.choices) > 0
            and response.choices[0].message
            and response.choices[0].message.content
        ):
            result = response.choices[0].message.content.strip()
            log.info(f"SUCCESS — response length: {len(result)} chars")
            return result

        raise Exception(f"{MODEL} returned an empty response")

    except Exception as e:
        error_str = str(e)
        log.error(f"FAILED: {error_str[:200]}")
        raise Exception(
            "The model is temporarily unavailable. Please wait a moment and try again. "
            f"Error: {error_str[:200]}"
        )


def generate_sql(client, question, conversation_history=None):
    messages = [{"role": "system", "content": SQL_GENERATION_PROMPT}]

    if conversation_history:
        for entry in conversation_history:
            messages.append({"role": "user", "content": entry["question"]})
            if entry.get("sql"):
                messages.append({"role": "assistant", "content": entry["sql"]})

    messages.append({"role": "user", "content": question})

    sql = call_llm(client, messages, max_tokens=256, temperature=0)

    # Clean up common LLM formatting artifacts
    if sql.startswith("```sql"):
        sql = sql[6:]
    if sql.startswith("```"):
        sql = sql[3:]
    if sql.endswith("```"):
        sql = sql[:-3]
    sql = sql.strip()

    return sql


def execute_sql(sql):
    conn = get_db_connection()
    try:
        cursor = conn.execute(sql)
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()
        results = [dict(row) for row in rows]
        return {"columns": columns, "rows": results, "error": None}
    except Exception as e:
        return {"columns": [], "rows": [], "error": str(e)}
    finally:
        conn.close()


def generate_summary(client, question, results):
    if results["error"]:
        return f"There was an error running the query: {results['error']}"

    if not results["rows"]:
        return "No results found for your query. Try adjusting your question or date range."

    results_text = f"Columns: {results['columns']}\n"
    for row in results["rows"][:20]:
        results_text += str(row) + "\n"

    if len(results["rows"]) > 20:
        results_text += f"... and {len(results['rows']) - 20} more rows"

    messages = [
        {"role": "system", "content": SUMMARY_PROMPT},
        {"role": "user", "content": f"Question: {question}\n\nResults:\n{results_text}"},
    ]

    return call_llm(client, messages, max_tokens=100, temperature=0.3)


def ask(question, api_key=None, conversation_history=None):
    """
    Main entry point: takes a natural language question,
    returns SQL, results, and a plain English summary.
    """
    log.info(f"=== NEW QUERY: {question} ===")
    client = get_client(api_key)

    log.info("Step 1: Generating SQL...")
    sql = generate_sql(client, question, conversation_history)
    log.info(f"Generated SQL: {sql[:200]}")

    if sql.startswith("CANNOT_QUERY:"):
        return {
            "sql": None,
            "results": {"columns": [], "rows": [], "error": None},
            "summary": sql.replace("CANNOT_QUERY:", "").strip(),
            "success": False,
        }

    log.info("Step 2: Executing SQL...")
    results = execute_sql(sql)
    log.info(f"Results: {len(results['rows'])} rows, error: {results['error']}")

    if results["error"]:
        summary = f"The query encountered an error: {results['error']}. Try rephrasing your question."
    else:
        log.info("Step 3: Generating summary...")
        summary = generate_summary(client, question, results)
        log.info(f"Summary: {summary[:100]}")

    log.info("=== QUERY COMPLETE ===")
    return {
        "sql": sql,
        "results": results,
        "summary": summary,
        "success": results["error"] is None,
    }
