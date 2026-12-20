# CareerMax AI — Hackathon MVP

A multi-agent career platform:

* **JobMax:** resume/job-description matching, skill gaps, and truthful resume suggestions.
* **InterviewIQ:** practice questions and structured answer feedback.
* **CTCMax:** compensation comparison and negotiation checklist.
* **Orchestrator:** combines the agents into a readable Career Success Report.
* **Career Evidence Graph:** links detected job requirements to candidate-provided resume/profile evidence and marks unsupported requirements as not found.
* **ATS compatibility estimate:** reports curated technical keyword coverage, matched requirements, and missing evidence.
* **Resume management:** upload PDF/DOCX/TXT resumes and delete the uploaded file and in-memory profile text.
* **Report export:** copy the report or use Print / Save as PDF in the browser.

## Stack

Next.js 14 + TypeScript frontend; Python 3.11 + FastAPI backend; SQLite by default (PostgreSQL supported); optional OpenAI and Gemini providers. Demo mode works without API keys.

## Windows setup

### Backend

```powershell
cd backend
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend (second terminal)

```powershell
cd frontend
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

Open http://localhost:3000.

Edit `backend/.env` to add `OPENAI\_API\_KEY` and/or `GEMINI\_API\_KEY`. Leave blank for demo mode.

## Docker

From the project root: `docker compose up --build`
Stop: `docker compose down`

## Tests

From `backend/`: `pytest -q`

## API

* `POST /api/jobmax/analyze`
* `POST /api/interviewiq/question`
* `POST /api/interviewiq/evaluate`
* `POST /api/ctcmax/analyze`
* `POST /api/career/report`
* `POST /api/resume/upload`
* `DELETE /api/resume/{resume\_id}`
* `POST /api/ats/score`
* `GET /health`

## Demo flow

1. Enter candidate profile and resume evidence.
2. Paste a job description and run JobMax.
3. Generate an InterviewIQ question and evaluate an answer.
4. Compare current/offered CTC with CTCMax.
5. Generate the combined Career Success Report.
6. Review the Career Evidence Graph; requirements not found in the supplied profile are explicitly marked.
7. Select **Print / Save as PDF** to export a shareable report.

## Important limitations

ATS compatibility is a curated technical keyword coverage estimate, not an employer ATS score. Evidence means a term was detected in the supplied resume/profile; it does not independently verify proficiency. Fit and interview scores are heuristic coaching signals, not hiring predictions. CTC calculations use user-entered numbers and are not market benchmarks. Never add skills or experience the candidate does not actually have. This MVP does not scrape job boards or submit applications.



## InterviewIQ question bank (v4)

* Generate 3, 5, 10, or 15 practice questions from the current job description.
* Questions are focused on technologies and responsibilities detected in the JD.
* Select any question to practice and evaluate an answer.
* Delete an individual question or clear the entire question bank.
* Question generation uses the configured OpenAI/Gemini provider when available and clearly labels demo/fallback generation.



## v5 InterviewIQ backend fix

* Fixed the question-generator argument mismatch that caused a backend TypeError.
* Passes the complete job description context into question generation.
* Keeps JD-detected skills first, then adds relevant role scenarios to reach the requested question count.
* Adds fallback behavior when an AI provider returns an empty response.
* Adds regression tests for JD context and fallback behavior.

## Streamlit Community Cloud deployment

This repository now includes a native Streamlit interface at `streamlit\_app.py`.

1. In Streamlit Community Cloud, create an app from this GitHub repository and the `main` branch.
2. Set **Main file path** to `streamlit\_app.py` (repository root).
3. Streamlit will install dependencies from the root-level `requirements.txt`.
4. Optional: add `OPENAI\_API\_KEY` and/or `GEMINI\_API\_KEY` in the app's **Settings → Secrets**. Without keys, the app uses its built-in demo/fallback responses.
5. SQLite is used by default. Streamlit Community Cloud's local filesystem is not durable across all redeployments/restarts, so treat this as an MVP/demo database rather than permanent storage.

Do not select `backend/app/database.py` as the Streamlit main file. It is a database module, not a user interface.

Run locally from the repository root:

```bash
python -m pip install -r requirements.txt
streamlit run streamlit\_app.py

## Hackathon Presentation

- [View Presentation (PDF)](presentations/CareerMax_AI_Hackathon_Pitch.pdf)

## High_Level_System_Diagram

https://github.com/Showkat1/careermax-ai/blob/main/docs/CareerMax_AI_High_Level_System_Diagram.md

## Live Application

[CareerMax AI – Live Demo](https://careermax-ai.streamlit.app/)

