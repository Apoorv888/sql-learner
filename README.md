# 🚀 SQL Learner - Interactive SQL Practice Platform

A modern, full-stack SQL learning and evaluation platform powered by **Flask**, **DuckDB**, and **Google Gemini AI**. Practice real-world SQL queries, test your solutions against automated test cases, and get intelligent AI feedback and hints.

---

## ✨ Features

- 🎯 **Curated Problem Sets**: Categorized by difficulty (Easy, Medium, Hard) covering Joins, Aggregations, Window Functions, CTEs, and Subqueries.
- ⚡ **Blazing Fast In-Memory / File Database**: Uses DuckDB for analytical SQL query execution.
- 🤖 **AI-Powered Hints & Feedback**: Integrated with Google Gemini for real-time query explanations, performance tips, and debugging hints.
- 📊 **Interactive Query Runner**: Run custom SQL queries, inspect table schemas, and view real-time tabular output.
- 📈 **History & Progress Tracking**: Keep track of previous query submissions and success rates.
- 🎨 **Modern Dark UI**: Sleek, responsive interface with code syntax highlighting and modern CSS design tokens.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Flask
- **Database Engine**: DuckDB
- **AI / LLM**: Google Gemini API
- **Frontend**: HTML5, Vanilla CSS3 (Custom Design System), JavaScript (Monaco / Highlight.js / Custom Query Editor)
- **Testing**: Pytest

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/Apoorv888/sql-learner.git
cd sql-learner
```

### 2. Create and activate a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and set your configuration (including `GEMINI_API_KEY` for AI features):
```bash
cp .env.example .env
```

### 5. Run the Application
```bash
python app.py
```
Open your browser and navigate to: `http://localhost:5000`

---

## 🧪 Running Tests

To run the test suite:
```bash
pytest
```

---

## 📁 Project Structure

```text
├── app.py                     # Application entry point and factory
├── config.py                  # Environment & App configuration
├── data/                      # Sample datasets and DuckDB storage
├── docs/                      # Documentation and guides
├── problems/                  # Problem definitions and seed data
├── src/
│   ├── models/                # Domain models
│   ├── repositories/          # DuckDB and dataset managers
│   ├── routes/                # Flask Blueprints (Views & APIs)
│   └── services/              # Query execution & AI services
├── static/                    # CSS, JS, and UI assets
├── templates/                 # Jinja2 HTML templates
└── tests/                     # Unit and integration tests
```

---

## 📜 License
MIT License
