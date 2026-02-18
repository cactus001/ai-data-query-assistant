"""
Financial Query Assistant
A natural language interface for querying financial data.
"""

import os
import streamlit as st
import pandas as pd

# --- Streamlit Cloud secrets support ---
# On Streamlit Cloud, secrets are set via the web UI.
# This bridges them to env vars so query_engine.py works unchanged.
if not os.getenv("OPENROUTER_API_KEY"):
    try:
        os.environ["OPENROUTER_API_KEY"] = st.secrets["OPENROUTER_API_KEY"]
    except (KeyError, FileNotFoundError):
        pass

# --- Auto-seed database if missing (needed for Streamlit Cloud) ---
DB_PATH = os.path.join(os.path.dirname(__file__), "financial_data.db")
if not os.path.exists(DB_PATH):
    from seed_database import seed
    seed()

from query_engine import ask

# --- Page Config ---
st.set_page_config(
    page_title="Financial Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Product UI Theme (Light, Teal, Clean) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global light background */
    .stApp {
        background-color: #f7f8fa;
        font-family: 'Inter', sans-serif;
        color: #1a2b3c;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e8ecf0;
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #5a6b7b;
        font-size: 0.88rem;
    }

    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #0d6b5e;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
    }

    section[data-testid="stSidebar"] .stMarkdown strong {
        color: #1a2b3c;
    }

    section[data-testid="stSidebar"] .stMarkdown hr {
        border-color: #e8ecf0;
    }

    section[data-testid="stSidebar"] .stMarkdown a {
        color: #0d6b5e;
    }

    /* Hero header card */
    .de-hero {
        background: #ffffff;
        border: 1px solid #e8ecf0;
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    .de-hero .de-badge {
        display: inline-block;
        background: #e6f5f2;
        color: #0d6b5e;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        padding: 0.25rem 0.7rem;
        border-radius: 20px;
        margin-bottom: 0.8rem;
    }

    .de-hero h1 {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0d3b35;
        margin: 0 0 0.4rem 0;
        line-height: 1.25;
    }

    .de-hero h1 span {
        color: #0d6b5e;
    }

    .de-hero p {
        font-size: 0.95rem;
        color: #5a6b7b;
        margin: 0;
        max-width: 600px;
        line-height: 1.6;
    }

    /* Suggestion buttons */
    .stButton > button {
        background: #ffffff !important;
        border: 1px solid #e0e5ea !important;
        color: #1a2b3c !important;
        border-radius: 10px !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        padding: 0.6rem 1rem !important;
        transition: all 0.2s ease !important;
        font-family: 'Inter', sans-serif !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03) !important;
    }

    .stButton > button:hover {
        background: #f0faf8 !important;
        border-color: #0d6b5e !important;
        color: #0d6b5e !important;
        box-shadow: 0 2px 8px rgba(13, 107, 94, 0.08) !important;
    }

    /* Primary button (Ask) */
    .stButton > button[kind="primary"] {
        background: #0d6b5e !important;
        border: none !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 8px rgba(13, 107, 94, 0.2) !important;
    }

    .stButton > button[kind="primary"]:hover {
        background: #0a5a4f !important;
        box-shadow: 0 4px 12px rgba(13, 107, 94, 0.3) !important;
    }

    /* Text input */
    .stTextInput > div > div > input {
        background: #ffffff !important;
        border: 1px solid #e0e5ea !important;
        color: #1a2b3c !important;
        caret-color: #0d6b5e !important;
        border-radius: 10px !important;
        font-size: 0.95rem !important;
        padding: 0.8rem 1rem !important;
        font-family: 'Inter', sans-serif !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03) !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: #0d6b5e !important;
        box-shadow: 0 0 0 2px rgba(13, 107, 94, 0.12) !important;
        color: #1a2b3c !important;
        caret-color: #0d6b5e !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: #a0aab4 !important;
    }

    .stTextInput label {
        color: #5a6b7b !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
    }

    /* Summary box */
    .de-summary {
        background: #ffffff;
        border: 1px solid #e0e5ea;
        border-left: 3px solid #0d6b5e;
        padding: 1.2rem 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 0.8rem 0;
        font-size: 0.95rem;
        line-height: 1.7;
        color: #1a2b3c;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    /* Question label */
    .de-question {
        color: #0d6b5e;
        font-size: 0.9rem;
        font-weight: 600;
        margin-bottom: 0.3rem;
    }

    /* Dataframe */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stDataFrame"] > div {
        border-radius: 12px;
        border: 1px solid #e0e5ea;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    /* Expander */
    div[data-testid="stExpander"] {
        background: #ffffff;
        border: 1px solid #e0e5ea;
        border-radius: 10px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }

    div[data-testid="stExpander"] summary {
        color: #5a6b7b;
        font-size: 0.85rem;
    }

    div[data-testid="stExpander"] summary:hover {
        color: #0d6b5e;
    }

    /* Section label */
    .de-section-label {
        color: #8a95a0;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.8rem;
    }

    /* Horizontal rules */
    hr {
        border-color: #e8ecf0 !important;
    }

    /* Empty state */
    .de-empty {
        text-align: center;
        padding: 4rem 2rem;
    }

    .de-empty-icon {
        width: 56px;
        height: 56px;
        background: #e6f5f2;
        border-radius: 14px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        margin-bottom: 1rem;
        color: #0d6b5e;
    }

    .de-empty h3 {
        color: #1a2b3c;
        font-size: 1.05rem;
        font-weight: 600;
        margin: 0 0 0.4rem 0;
    }

    .de-empty p {
        color: #8a95a0;
        font-size: 0.9rem;
        margin: 0;
    }

    /* Metric cards row */
    .de-metrics {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .de-metric {
        background: #ffffff;
        border: 1px solid #e0e5ea;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        flex: 1;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    .de-metric-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: #8a95a0;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin: 0;
    }

    .de-metric-value {
        font-size: 1.4rem;
        font-weight: 700;
        color: #0d3b35;
        margin: 0.2rem 0 0 0;
    }

    .de-metric-badge {
        display: inline-block;
        background: #e6f5f2;
        color: #0d6b5e;
        font-size: 0.7rem;
        font-weight: 600;
        padding: 0.15rem 0.5rem;
        border-radius: 10px;
        margin-left: 0.4rem;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# --- Hero Header ---
st.markdown("""
<div class="de-hero">
    <div class="de-badge">Financial Intelligence</div>
    <h1>Ask your data <span>anything</span></h1>
    <p>Query financial data in plain English. Get instant insights, summaries, and tables — no SQL required.</p>
</div>
""", unsafe_allow_html=True)

# --- Metric Cards ---
st.markdown("""
<div class="de-metrics">
    <div class="de-metric">
        <p class="de-metric-label">Total Transactions</p>
        <p class="de-metric-value">800</p>
    </div>
    <div class="de-metric">
        <p class="de-metric-label">Regions</p>
        <p class="de-metric-value">3 <span class="de-metric-badge">US · EU · UK</span></p>
    </div>
    <div class="de-metric">
        <p class="de-metric-label">Merchants</p>
        <p class="de-metric-value">20</p>
    </div>
    <div class="de-metric">
        <p class="de-metric-label">Date Range</p>
        <p class="de-metric-value">Jul '25 – Jan '26</p>
    </div>
</div>
""", unsafe_allow_html=True)


# --- Sidebar ---
st.sidebar.markdown("### About")
st.sidebar.markdown(
    "A **natural language query interface** for financial data. "
    "Ask questions in plain English and get instant "
    "insights from transactions, spend, and operations data."
)
st.sidebar.markdown("---")
st.sidebar.markdown("### How It Works")
st.sidebar.markdown(
    "1. Type a question in plain English\n"
    "2. AI translates it to a database query\n"
    "3. Query runs against the financial dataset\n"
    "4. Results shown as table + plain English summary"
)
st.sidebar.markdown("---")
st.sidebar.markdown(
    "*Built by [Namratha Shivani Nuthi](https://www.linkedin.com/in/namrathashivani144/) "
    "as a product prototype.*"
)


# --- Session State ---
if "conversation" not in st.session_state:
    st.session_state.conversation = []


def set_suggestion(text):
    st.session_state.question_input = text


def clear_conversation():
    st.session_state.conversation = []
    st.session_state.question_input = ""


# --- Suggested Questions ---
SUGGESTIONS = [
    "What were the top 5 spending categories last quarter?",
    "Show me all unapproved transactions over $5,000",
    "Compare total spend across all regions for Q4 2025",
    "Which merchants had the highest total spend?",
    "How many transactions were approved within 24 hours?",
    "What was our total monthly spend from July to January?",
]

st.markdown('<div class="de-section-label">Suggested Questions</div>', unsafe_allow_html=True)
cols = st.columns(3)
for i, suggestion in enumerate(SUGGESTIONS):
    with cols[i % 3]:
        st.button(
            suggestion,
            key=f"sug_{i}",
            use_container_width=True,
            on_click=set_suggestion,
            args=(suggestion,),
        )

# --- Query Input ---
st.markdown("---")
if st.session_state.get("clear_input"):
    st.session_state.question_input = ""
    del st.session_state.clear_input

question = st.text_input(
    "Ask a question about your data",
    placeholder="e.g., What were the top spending categories last quarter?",
    key="question_input",
)

col_ask, col_clear = st.columns([1, 5])
with col_ask:
    ask_clicked = st.button("Ask", type="primary", use_container_width=True)
with col_clear:
    st.button("Clear conversation", on_click=clear_conversation)


# --- Process Query ---
if ask_clicked and question:
    with st.spinner("Analyzing your question..."):
        try:
            history = [
                {"question": entry["question"], "sql": entry["response"]["sql"]}
                for entry in st.session_state.conversation
                if entry["response"]["sql"]
            ]

            response = ask(question, conversation_history=history)

            st.session_state.conversation.append({
                "question": question,
                "response": response,
            })

            st.session_state.clear_input = True
            st.rerun()

        except ValueError as e:
            st.error(f"Configuration error: {e}")
        except Exception as e:
            st.error(f"Something went wrong: {e}")


# --- Display Conversation ---
if st.session_state.conversation:
    st.markdown("---")

    for i, entry in enumerate(reversed(st.session_state.conversation)):
        q = entry["question"]
        r = entry["response"]
        idx = len(st.session_state.conversation) - i

        st.markdown(f'<div class="de-question">Q{idx}: {q}</div>', unsafe_allow_html=True)

        # Summary
        st.markdown(f'<div class="de-summary">{r["summary"]}</div>', unsafe_allow_html=True)

        # Results table
        if r["results"]["rows"]:
            df = pd.DataFrame(r["results"]["rows"])
            st.dataframe(df, use_container_width=True, hide_index=True)

        # SQL (collapsible)
        if r["sql"]:
            with st.expander("View generated SQL"):
                st.code(r["sql"], language="sql")

        st.markdown("")

else:
    # Empty state
    st.markdown("---")
    st.markdown("""
    <div class="de-empty">
        <div class="de-empty-icon">✦</div>
        <h3>Ask your first question</h3>
        <p>Type a question above or click a suggestion to get started.</p>
    </div>
    """, unsafe_allow_html=True)
