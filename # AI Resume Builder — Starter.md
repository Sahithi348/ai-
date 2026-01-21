# AI Resume Builder — Starter

This is a minimal starter project for an AI Resume Builder.

What it includes
- FastAPI backend with endpoints:
  - `POST /generate-summary` — generate a short professional summary from resume text
  - `POST /tailor-bullets` — generate ATS keywords + tailored resume bullets for a job posting
- Simple LLM client using the OpenAI API (replaceable)

Requirements
- Python 3.10+
- An OpenAI API key set as environment variable `OPENAI_API_KEY` (for actual LLM calls)

Run locally (development)
1. Create and activate a venv:
   - python -m venv .venv && source .venv/bin/activate
2. Install:
   - pip install -r backend/requirements.txt
3. Set your OpenAI key:
   - export OPENAI_API_KEY="sk-..."
4. Run:
   - uvicorn backend.app.main:app --reload --port 8000

Try endpoints
- `POST http://localhost:8000/generate-summary` with JSON:
  {
    "resume_text": "Your full resume text here",
    "target_role": "Software Engineer",
    "length": "short"
  }
- `POST http://localhost:8000/tailor-bullets` with JSON:
  {
    "resume_text": "...",
    "job_description": "...",
    "bullets": 6
  }

Simple frontend
Open `frontend/index.html` in a browser (or run a static server). It calls the API at `/generate-summary` and `/tailor-bullets` — if hosting the API on another host/port, update the JavaScript fetch URLs.

Next steps
- Add resume file upload & parsing (PDF/DOCX -> text)
- Add authentication & user projects storage (Postgres)
- Add templates & PDF export
- Improve prompts, add few-shot examples or fine-tune model
- Add tests and CI