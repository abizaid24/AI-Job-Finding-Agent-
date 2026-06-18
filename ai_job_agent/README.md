# 🤖 AI Job Application Agent

Upload your resume → AI extracts your skills → finds the best matching jobs → writes personalized cover letters.

Built with **Mistral AI** + **LangGraph** + **Streamlit**.

---

## What it does

| Feature | Details |
|---|---|
| Resume Parser | Extracts text from any PDF resume |
| AI Resume Analyzer | Mistral reads your resume and pulls out skills, experience, education |
| Job Matching | Scores every job 0–100% based on your profile |
| Cover Letter Generator | Personalized, non-generic cover letter for any job |
| LangGraph Agent | Runs all steps in a pipeline — one click does everything |

---

## Project Structure

```
ai_job_agent/
├── app.py                  ← Main Streamlit app (run this)
├── config.py               ← API keys and settings
├── requirements.txt
├── .env                    ← Create this yourself (see below)
│
├── agents/
│   └── job_agent.py        ← LangGraph pipeline
│
├── tools/
│   ├── resume_parser.py    ← PDF → text
│   ├── resume_analyzer.py  ← text → structured JSON via Mistral
│   ├── job_search.py       ← load and filter jobs
│   ├── matcher.py          ← scoring logic
│   └── cover_letter.py     ← cover letter via Mistral
│
├── data/
│   └── sample_jobs.json    ← 18 sample job listings
│
└── utils/
    └── helpers.py          ← UI helper functions
```

---

## Setup

### 1. Clone / download the project

```bash
cd ai_job_agent
```

### 2. Create virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API key

Create a `.env` file in the project root:

```
MISTRAL_API_KEY=your_key_here
```

Get your key at: https://console.mistral.ai

### 5. Run the app

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## How to use

1. **📄 Resume tab** — Upload your PDF resume and click *Analyze with Mistral AI*
2. **💼 Jobs tab** — Click *Find Jobs* to see ranked matches, OR click *Run AI Agent* to run the full LangGraph pipeline automatically
3. **✉️ Cover Letter tab** — Pick any job and click *Generate Cover Letter*

Use the sidebar to adjust the minimum match score and max results shown.

---

## Phases (Learning Roadmap)

This project is built in phases — you can learn as you expand it:

| Phase | What to add | Concepts learned |
|---|---|---|
| ✅ Phase 1 (done) | Resume parsing + AI analysis + job matching | PyPDF, Mistral API, JSON parsing |
| ✅ Phase 2 (done) | LangGraph agent pipeline | StateGraph, Nodes, Edges |
| ✅ Phase 3 (done) | Cover letter generation | Prompt engineering |
| 🔲 Phase 4 | RAG with ChromaDB | Vector DB, embeddings, retrieval |
| 🔲 Phase 5 | Real job APIs (RemoteOK, Adzuna) | REST APIs, rate limiting |
| 🔲 Phase 6 | Browser automation with Playwright | Playwright, web scraping |
| 🔲 Phase 7 | Daily email digest | APScheduler, smtplib |

---

## Tech Stack

- **Streamlit** — UI
- **Mistral AI** — Resume analysis + cover letter generation
- **LangGraph** — Agent pipeline (StateGraph)
- **PyPDF** — PDF text extraction
- **Python-dotenv** — Environment variables

---

## Notes

- The job listings in `data/sample_jobs.json` are sample data. To use real jobs, connect to RemoteOK or Adzuna APIs (see Phase 5 above).
- Cover letters are best when you enter your name in the Cover Letter tab.
- If you change your resume, job results clear automatically so everything stays in sync.
