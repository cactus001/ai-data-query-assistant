"""
Seed script: Creates a SQLite database with realistic mock financial data
for the Natural Language Financial Query Assistant prototype.
"""

import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = "financial_data.db"

REGIONS = [
    (1, "US Operations", "USD", "United States"),
    (2, "EU Operations", "EUR", "Germany"),
    (3, "UK Operations", "GBP", "United Kingdom"),
]

CATEGORIES = [
    (1001, "Office Supplies", "Expense"),
    (1002, "Software Subscriptions", "Expense"),
    (1003, "Travel & Entertainment", "Expense"),
    (1004, "Professional Services", "Expense"),
    (1005, "Marketing & Advertising", "Expense"),
    (1006, "Payroll", "Expense"),
    (1007, "Rent & Utilities", "Expense"),
    (1008, "Insurance", "Expense"),
    (1009, "Equipment & Hardware", "Expense"),
    (1010, "Shipping & Logistics", "Expense"),
    (2001, "Product Revenue", "Revenue"),
    (2002, "Service Revenue", "Revenue"),
    (2003, "Subscription Revenue", "Revenue"),
    (3001, "Accounts Receivable", "Asset"),
    (3002, "Cash & Equivalents", "Asset"),
    (4001, "Accounts Payable", "Liability"),
    (4002, "Accrued Expenses", "Liability"),
]

MERCHANTS = [
    (301, "Staples", "Office Supplies"),
    (302, "AWS", "Software Subscriptions"),
    (303, "Google Cloud", "Software Subscriptions"),
    (304, "Slack Technologies", "Software Subscriptions"),
    (305, "WeWork", "Rent & Utilities"),
    (306, "Delta Airlines", "Travel & Entertainment"),
    (307, "Hilton Hotels", "Travel & Entertainment"),
    (308, "Deloitte", "Professional Services"),
    (309, "McKinsey & Co", "Professional Services"),
    (310, "HubSpot", "Marketing & Advertising"),
    (311, "Google Ads", "Marketing & Advertising"),
    (312, "Meta Ads", "Marketing & Advertising"),
    (313, "ADP Payroll", "Payroll"),
    (314, "Allianz Insurance", "Insurance"),
    (315, "Dell Technologies", "Equipment & Hardware"),
    (316, "FedEx", "Shipping & Logistics"),
    (317, "UPS", "Shipping & Logistics"),
    (318, "Figma", "Software Subscriptions"),
    (319, "Salesforce", "Software Subscriptions"),
    (320, "Cushman & Wakefield", "Rent & Utilities"),
]

MERCHANT_CATEGORY_MAP = {
    "Office Supplies": 1001,
    "Software Subscriptions": 1002,
    "Travel & Entertainment": 1003,
    "Professional Services": 1004,
    "Marketing & Advertising": 1005,
    "Payroll": 1006,
    "Rent & Utilities": 1007,
    "Insurance": 1008,
    "Equipment & Hardware": 1009,
    "Shipping & Logistics": 1010,
}

AMOUNT_RANGES = {
    1001: (50, 2500),
    1002: (200, 15000),
    1003: (100, 8000),
    1004: (2000, 50000),
    1005: (500, 25000),
    1006: (5000, 80000),
    1007: (3000, 25000),
    1008: (1000, 10000),
    1009: (500, 20000),
    1010: (100, 5000),
}


def create_tables(conn):
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS regions (
            region_id INTEGER PRIMARY KEY,
            region_name TEXT NOT NULL,
            currency TEXT NOT NULL,
            country TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT NOT NULL,
            category_type TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS merchants (
            merchant_id INTEGER PRIMARY KEY,
            merchant_name TEXT NOT NULL,
            category TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            txn_id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE NOT NULL,
            category_id INTEGER NOT NULL,
            merchant_id INTEGER,
            merchant_name TEXT,
            amount DECIMAL(12,2) NOT NULL,
            currency TEXT NOT NULL,
            region TEXT NOT NULL,
            approved INTEGER NOT NULL DEFAULT 0,
            approved_at DATETIME,
            description TEXT,
            FOREIGN KEY (category_id) REFERENCES categories(category_id),
            FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id)
        )
    """)

    conn.commit()


def seed_reference_data(conn):
    cursor = conn.cursor()

    for region in REGIONS:
        cursor.execute(
            "INSERT OR REPLACE INTO regions VALUES (?, ?, ?, ?)", region
        )

    for category in CATEGORIES:
        cursor.execute(
            "INSERT OR REPLACE INTO categories VALUES (?, ?, ?)", category
        )

    for merchant in MERCHANTS:
        cursor.execute(
            "INSERT OR REPLACE INTO merchants VALUES (?, ?, ?)", merchant
        )

    conn.commit()


def generate_transactions(conn, num_transactions=800):
    cursor = conn.cursor()
    random.seed(42)

    start_date = datetime(2025, 7, 1)
    end_date = datetime(2026, 1, 31)
    date_range = (end_date - start_date).days

    expense_merchants = [m for m in MERCHANTS if m[2] in MERCHANT_CATEGORY_MAP]

    descriptions_map = {
        1001: ["Office supplies order", "Printer cartridges", "Desk accessories", "Stationery restock"],
        1002: ["Monthly subscription", "Annual license renewal", "Seat upgrade", "Platform fee"],
        1003: ["Client dinner", "Flight booking", "Hotel stay", "Conference registration", "Team offsite"],
        1004: ["Consulting engagement", "Audit services", "Legal review", "Advisory retainer"],
        1005: ["Ad campaign spend", "Social media ads", "Content marketing", "SEO services", "Event sponsorship"],
        1006: ["Monthly payroll", "Payroll processing fee", "Bonus payout"],
        1007: ["Monthly rent", "Utilities payment", "Office maintenance", "Coworking space"],
        1008: ["Quarterly premium", "Policy renewal", "Liability coverage"],
        1009: ["Laptop purchase", "Monitor order", "Server hardware", "Networking equipment"],
        1010: ["Package shipping", "Freight charges", "Express delivery", "Warehouse logistics"],
    }

    for i in range(num_transactions):
        merchant = random.choice(expense_merchants)
        merchant_id, merchant_name, merchant_category = merchant
        category_id = MERCHANT_CATEGORY_MAP[merchant_category]

        region = random.choice(REGIONS)
        region_name = region[1]
        currency = region[2]

        txn_date = start_date + timedelta(days=random.randint(0, date_range))

        low, high = AMOUNT_RANGES[category_id]
        amount = round(random.uniform(low, high), 2)

        # ~85% of transactions are approved
        approved = 1 if random.random() < 0.85 else 0

        # Approval delay: most within 24h, some take longer
        if approved:
            delay_hours = random.choices(
                [random.randint(1, 24), random.randint(25, 72), random.randint(73, 168)],
                weights=[0.7, 0.2, 0.1],
                k=1
            )[0]
            approved_at = txn_date + timedelta(hours=delay_hours)
            approved_at_str = approved_at.strftime("%Y-%m-%d %H:%M:%S")
        else:
            approved_at_str = None

        descriptions = descriptions_map.get(category_id, ["General transaction"])
        description = random.choice(descriptions)

        cursor.execute("""
            INSERT INTO transactions
            (date, category_id, merchant_id, merchant_name, amount, currency, region, approved, approved_at, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            txn_date.strftime("%Y-%m-%d"),
            category_id,
            merchant_id,
            merchant_name,
            amount,
            currency,
            region_name,
            approved,
            approved_at_str,
            description,
        ))

    conn.commit()
    print(f"Seeded {num_transactions} transactions.")


def print_summary(conn):
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM transactions")
    print(f"Total transactions: {cursor.fetchone()[0]}")

    cursor.execute("SELECT region, COUNT(*), ROUND(SUM(amount), 2) FROM transactions GROUP BY region")
    print("\nBy region:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} txns, ${row[2]:,.2f}")

    cursor.execute("""
        SELECT c.category_name, COUNT(*), ROUND(SUM(t.amount), 2)
        FROM transactions t
        JOIN categories c ON t.category_id = c.category_id
        GROUP BY c.category_name
        ORDER BY SUM(t.amount) DESC
        LIMIT 5
    """)
    print("\nTop 5 categories by spend:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} txns, ${row[2]:,.2f}")


def seed():
    """Create and populate the database."""
    conn = sqlite3.connect(DB_PATH)
    create_tables(conn)
    seed_reference_data(conn)
    generate_transactions(conn)
    print_summary(conn)
    conn.close()
    print(f"\nDatabase created at: {DB_PATH}")


if __name__ == "__main__":
    seed()
