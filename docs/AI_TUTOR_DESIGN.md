# AI Tutor Engine Design & Prompt Architecture

## 1. Overview & Pedagogical Philosophy

The **AI Tutor Engine** is the core intelligence layer of SQL Learner. Rather than behaving like an automated code-completion engine or answer bot, it acts as a **Socratic mentor** specializing in relational database theory, SQL query execution pipelines, and data engineering mental models.

### Core Pedagogical Directives
1. **Never Give Away the Direct Code by Default**: The tutor must explain the logical structure, relational execution steps, and conceptual misunderstandings. It must refuse to spit out raw corrected SQL queries unless the user's profile explicitly overrides this.
2. **One Tiered Clue at a Time**:
   - **Tier 1 (Conceptual Clue)**: Directs attention to the SQL execution phase (e.g. `FROM` vs `WHERE` vs `GROUP BY`).
   - **Tier 2 (Clause & Grain Clue)**: Asks about row granularity and aggregation state.
   - **Tier 3 (Structural Clue)**: Identifies the exact clause needing modification without writing the complete query.
3. **Bilingual Hinglish / Plain English Mode**: Translates abstract relational algebra into intuitive, memorable everyday analogies.
4. **Execution Pipeline Post-Mortem**: After a pass, details the query execution flow step-by-step to cement structural understanding.

---

## 2. Google GenAI SDK (`google-genai`) Integration

The application uses the official modern `google-genai` Python library:
```python
from google import genai
from google.genai import types

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
```
Model selection defaults to `gemini-2.5-flash` for low latency and high instruction-following accuracy.

---

## 3. Context Pruning & Token Optimization

To prevent token bloat and maintain fast response times, the `ContextPruner` constructs targeted payloads:

```text
Targeted Context Window
├── System Persona & Guardrails (Static system instructions)
├── Current Problem Specification (Title, difficulty, learning objective)
├── Minimal Dataset Schema (Table names, column names, column types, 3 sample rows)
├── User's Current Query Draft
├── Runtime Execution Signal (DuckDB Error string OR Result Diff)
├── Active Hint Level & Learner Profile (e.g. known weaknesses in GROUP BY)
└── Teaching Style Config (Hinglish, Socratic mode)
```

---

## 4. Structured JSON Response Contracts

All AI interactions leverage strict JSON schemas parsed into **Pydantic** models.

### 4.1 Hint Contract (`HintResponse`)
```json
{
  "mode": "hint",
  "hint_level": 1,
  "concept": "WHERE vs HAVING execution timing",
  "thought_process": "User is trying to filter an aggregate AVG() inside WHERE clause before GROUP BY runs.",
  "socratic_question": "Think about when AVG(salary) is calculated: before or after rows are grouped by department?",
  "message": "WHERE clause individual rows pe filter karta hai, jabki GROUP BY ke baad banne wale aggregate groups ko filter karne ke liye HAVING use hota hai.",
  "reveals_solution": false,
  "next_hint_level": 2
}
```

### 4.2 Error Explanation Contract (`ErrorExplanationResponse`)
```json
{
  "mode": "explain_error",
  "error_category": "AGGREGATE_IN_WHERE",
  "root_cause_hinglish": "DuckDB ne error diya kyunki WHERE clause mein aggregate function AVG() allow nahi hota.",
  "why_it_happens": "SQL execution pipeline mein WHERE clause individual raw records ko filter karta hai, is point pe groups exist hi nahi karte.",
  "guiding_question": "Aggregate results ko filter karne ke liye kaunsa clause use kiya jata hai?",
  "relational_step_involved": "WHERE vs HAVING"
}
```

### 4.3 Query Review Contract (`QueryReviewResponse`)
```json
{
  "mode": "review_query",
  "correctness_score": 100,
  "execution_flow": [
    "1. FROM employees scans the raw table.",
    "2. GROUP BY department groups rows into department partitions.",
    "3. HAVING AVG(salary) > 50000 filters out partitions with lower average salaries.",
    "4. SELECT extracts the department and calculated average salary."
  ],
  "strengths": ["Clean indentation", "Proper use of HAVING"],
  "optimization_tips": ["Consider indexing department column for large datasets"],
  "learning_takeaway": "Always remember: WHERE filters rows, HAVING filters groups."
}
```

### 4.4 Session Summary Contract (`SessionSummaryResponse`)
```json
{
  "mode": "session_summary",
  "topics_practiced": ["GROUP BY", "HAVING", "INNER JOIN"],
  "concepts_mastered": ["Group-level filtering with HAVING"],
  "weak_concepts": ["Aggregate aliases in ORDER BY"],
  "mistakes_identified": [
    {
      "category": "AGGREGATE_IN_WHERE",
      "count": 2,
      "recommendation": "Practice 2 more problems contrasting WHERE and HAVING."
    }
  ],
  "learning_score_increment": 45,
  "encouragement": "Bohot badhiya progress! Next session mein subqueries tackle karenge."
}
```

---

## 5. Offline Fallback & Reliability Handling

1. **API Key Missing**: If `GEMINI_API_KEY` is not present, the AI tutor panel displays a clear guidance banner while the core application (SQL execution, evaluation, progress tracking, and catalog) remains 100% functional with deterministic built-in problem hints.
2. **Rate Limit / Timeout**: If a call times out (after 8 seconds), the frontend provides a graceful retry button and local static clue.
3. **Malformed JSON Handling**: If Gemini outputs non-JSON or partial text, the parser extracts markdown blocks or falls back to raw text with safe sanitization.
