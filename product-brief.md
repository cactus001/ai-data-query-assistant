# Product Brief: Natural Language Financial Query Assistant
## For DualEntry's Accounting Intelligence Platform

---

### Problem

Finance teams using DualEntry manage complex, multi-entity financial data — thousands of transactions, dozens of accounts, multiple currencies. Today, when a CFO or controller needs an answer ("What were our top expense categories last quarter?" or "Which vendors had the biggest spend increase month-over-month?"), they either:

1. **Build a custom report manually** — slow, repetitive, requires knowing exactly which filters and fields to use
2. **Ask an analyst or data team** — creates a bottleneck, delays decisions by hours or days
3. **Export to Excel and dig through it** — error-prone, doesn't scale

DualEntry already has AI Suggestions and an AI Report Builder, but neither lets a user simply *ask a question in plain English* and get an instant, accurate answer from their own financial data.

---

### Opportunity

A **natural language query interface** that lets any finance user type a question and get an instant, accurate answer — pulled directly from their GL, AP/AR, and transaction data.

This is the missing piece in DualEntry's Accounting Intelligence stack. It turns every user into a power user without requiring SQL knowledge, report-building skills, or analyst support.

---

### User Persona

**Sarah, VP of Finance at a 200-person SaaS company**
- Manages 3 entities across US and EU
- Uses DualEntry daily for close management and reporting
- Frequently needs quick answers during board prep, investor calls, and budget reviews
- Not technical — doesn't write SQL, relies on pre-built dashboards
- Pain: "I know the data is in there, I just can't get to it fast enough."

---

### Proposed Solution

A conversational query bar embedded in the DualEntry dashboard that:

1. **Accepts natural language questions** — "Show me all transactions over $10K last month that weren't approved within 48 hours"
2. **Translates to SQL** — queries the underlying financial database
3. **Returns a clear answer** — formatted as a table, chart, or plain English summary
4. **Supports follow-ups** — "Now break that down by entity" or "Compare to the same period last year"

---

### Key Features (MVP)

| Feature | Description | Priority |
|---|---|---|
| Natural language input | Free-text query bar in the dashboard | P0 |
| Query-to-SQL translation | LLM converts question to SQL against the user's schema | P0 |
| Formatted results | Results displayed as table + plain English summary | P0 |
| Follow-up questions | Contextual follow-ups without re-stating the full query | P1 |
| Query history | Save and revisit past queries | P1 |
| Suggested questions | Pre-populated prompts based on common finance queries | P2 |
| Export to Excel/PDF | One-click export of query results | P2 |

---

### Success Metrics

| Metric | Target | Why it matters |
|---|---|---|
| Time-to-insight | < 30 seconds (vs. 15-60 min for manual reports) | Core value prop |
| Query accuracy | > 90% correct SQL generation on first attempt | Trust and adoption |
| Weekly active users | 40%+ of DualEntry users querying at least 1x/week within 3 months | Adoption signal |
| Report builder cannibalization | Monitor — should complement, not replace | Ensures additive value |
| NPS / satisfaction | > 8/10 on post-query feedback | User delight |

---

### How This Fits DualEntry's Roadmap

DualEntry's brand is **"AI-native ERP."** They've shipped OCR reading, auto bank matching, AI report builder, and AI suggestions. This feature is the natural next step — it makes the AI layer *conversational*, which is where the industry is heading (see: ChatGPT for enterprise data, Microsoft Copilot for Finance).

It also deepens the moat against legacy ERPs. NetSuite and Sage Intacct don't have anything like this. It becomes a demo-able, wow-factor feature that sales teams can use to close deals.

---

### Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Hallucinated or incorrect SQL | Validate generated SQL against schema before execution; show the SQL to advanced users for verification |
| Security — users querying data they shouldn't see | Respect existing DualEntry role-based access controls; filter queryable tables by user permissions |
| Ambiguous questions | Ask clarifying questions before executing; show confidence score |
| Performance on large datasets | Cache common queries; set query timeout limits; optimize with indexed views |

---

### Competitive Context

| Company | Natural Language Query? | Notes |
|---|---|---|
| DualEntry | No (AI Suggestions only) | Opportunity to lead |
| NetSuite | No | Analytics module is report-based |
| Sage Intacct | No | Traditional dashboards |
| QuickBooks | Limited (Intuit Assist, early) | Consumer-grade, not multi-entity |
| Microsoft Copilot for Finance | Yes (preview) | Enterprise-only, Dynamics-locked |

DualEntry has a window to ship this before it becomes table stakes.

---

### Build vs. Buy

**Build.** DualEntry already has the AI infrastructure (they run LLM-powered features across the product). The query translation layer is a natural extension of their existing AI stack. The schema awareness and permission model are already in place. This should be built in-house to maintain data security and tight integration with the existing platform.

---

*Prepared by Namratha Shivani Nuthi*
*February 2026*
