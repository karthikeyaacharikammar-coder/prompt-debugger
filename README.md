# Prompt Debugger | AI Prompt Optimization System

A Streamlit app that analyzes, scores, and rewrites AI prompts using a
rule-based analysis engine plus Google's Gemini API (via the current
`google-genai` SDK).

## Features

- Register / Login / Logout (PBKDF2-hashed passwords, SQLite)
- Prompt Debugger: clarity, specificity, context, structure, ambiguity,
  completeness scoring + detected issues + suggestions
- AI Improver: rewrite a prompt in 9 styles (Professional, Detailed,
  Creative, Technical, Interview, Academic, Concise, Structured, Beginner
  Friendly) via Gemini
- AI Assistant chatbot for free-form prompt help
- Template library across 6 categories
- History with CSV / PDF export
- Analytics dashboard (Plotly charts)
- Profile page
- Admin panel (first registered account becomes admin)
- Animated glassmorphism login page + collapsible dark-themed sidebar

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Add your Gemini API key to `.streamlit/secrets.toml`:

   ```toml
   GEMINI_API_KEY = "your-key-here"
   ```

   Get a key at https://aistudio.google.com/apikey. Never commit this file —
   it's already in `.gitignore`.

3. Run the app:

   ```bash
   python -m streamlit run app.py
   ```

   This opens automatically in your system's default browser
   (`.streamlit/config.toml` sets `headless = false`).

   To force it to open specifically in **Google Chrome** regardless of your
   default browser, use the launcher script instead:

   ```bash
   python run_app.py
   ```

   It starts the Streamlit server, waits for it to be ready, and opens
   `http://localhost:8501` in Chrome. If Chrome isn't found on the system,
   it falls back to the default browser and tells you why.

The SQLite database is created automatically at `data/prompt_debugger.db`
on first run. The first account you register becomes an admin.

## Project structure

```
prompt_debugger/
├── .streamlit/
│   ├── config.toml       # theme
│   └── secrets.toml      # GEMINI_API_KEY (not committed)
├── auth/
│   └── auth.py           # registration, login, password hashing
├── core/
│   ├── gemini_client.py  # google-genai wrapper (generate/improve/rewrite/chat)
│   ├── prompt_analyzer.py# rule-based scoring engine
│   └── templates_data.py # prompt template library
├── database/
│   └── db.py             # SQLite schema + queries
├── utils/
│   ├── export_utils.py   # CSV / PDF export
│   └── styling.py        # all CSS (global, login, sidebar, dashboard, animations, responsive)
├── data/                 # SQLite db lives here (gitignored)
└── app.py                # routing + all page renderers
```

## Notes

- If `GEMINI_API_KEY` is missing or invalid, prompt analysis (rule-based)
  still works — only the AI Improver and AI Assistant chatbot require it,
  and they show a friendly warning instead of crashing.
- Passwords are never stored in plaintext (PBKDF2-HMAC-SHA256, per-user salt).
