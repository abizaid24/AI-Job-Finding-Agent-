<div align="center">

# 🤖 AI Job Application Agent

### Intelligent Multi-Agent Job Search & Application Platform

Built with **Python**, **LangGraph**, **Mistral AI**, and **Streamlit**

An AI-powered application that analyzes resumes, matches candidates with relevant job opportunities, and generates personalized cover letters using autonomous AI agent workflows.

<p>

<img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>

<img src="https://img.shields.io/badge/LangGraph-Agentic%20AI-blue?style=for-the-badge"/>

<img src="https://img.shields.io/badge/Mistral-AI-orange?style=for-the-badge"/>

<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>

<img src="https://img.shields.io/badge/LLM-Powered-success?style=for-the-badge"/>

</p>

</div>

---

# 🚀 Overview

AI Job Application Agent is an intelligent career assistant that automates the job application workflow using Agentic AI.

The platform extracts information from resumes, analyzes candidate profiles using Large Language Models, matches users with suitable job opportunities, and generates personalized cover letters—all through an autonomous multi-step AI workflow powered by LangGraph.

This project demonstrates modern AI engineering by combining LLMs, agent workflows, document processing, and intelligent automation into a real-world application.

---

# ✨ Key Features

## 📄 Resume Analysis

- Upload PDF Resume
- Extract Resume Text
- Parse Candidate Information
- Skills Extraction
- Experience Analysis
- Education Detection

---

## 🤖 AI Resume Intelligence

Powered by **Mistral AI**

The AI automatically analyzes:

- Technical Skills
- Soft Skills
- Experience Level
- Career Summary
- Candidate Strengths
- Improvement Areas

---

## 💼 Intelligent Job Matching

- Resume vs Job Matching
- Match Score (0–100%)
- Skill Gap Analysis
- Ranked Job Recommendations
- Candidate Fit Evaluation

---

## ✍️ AI Cover Letter Generator

Generate personalized cover letters based on:

- Resume
- Selected Job
- Skills
- Experience
- Company Information

No generic templates.

---

## 🧠 Agentic AI Workflow

Powered by **LangGraph**

The AI Agent performs the complete workflow automatically:

```text
Resume Upload
      │
      ▼
Resume Parsing
      │
      ▼
AI Resume Analysis
      │
      ▼
Job Search
      │
      ▼
Job Matching
      │
      ▼
Cover Letter Generation
      │
      ▼
Final Results
```

One click executes the complete pipeline.

---

# 🏗 System Architecture

```text
                Streamlit UI
                     │
                     ▼
             LangGraph Agent
                     │
 ┌───────────┬──────────────┬──────────────┐
 │           │              │
Resume     Job Search   Cover Letter
Parser      Engine        Generator
 │           │              │
 └───────────┼──────────────┘
             │
             ▼
         Mistral AI
```

---

# 🛠 Technology Stack

| Category | Technologies |
|-----------|--------------|
| Language | Python 3.12 |
| AI Model | Mistral AI |
| Agent Framework | LangGraph |
| UI | Streamlit |
| PDF Processing | PyPDF |
| Prompt Engineering | LLM Prompting |
| Environment | Python-dotenv |

---

# 📂 Project Structure

```bash
ai-job-application-agent/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
│
├── agents/
│   └── job_agent.py
│
├── tools/
│   ├── resume_parser.py
│   ├── resume_analyzer.py
│   ├── job_search.py
│   ├── matcher.py
│   └── cover_letter.py
│
├── data/
│   └── sample_jobs.json
│
├── utils/
│
└── README.md
```

---

# ⚡ Quick Start

## Clone Repository

```bash
git clone https://github.com/abizaid24/AI-Job-Application-Agent.git

cd AI-Job-Application-Agent
```

---

## Create Virtual Environment

### Windows

```powershell
python -m venv .venv

.\.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv

source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

---

## Configure Environment

Create a `.env` file.

```env
MISTRAL_API_KEY=your_api_key_here
```

---

## Run Application

```bash
streamlit run app.py
```

Application:

```
http://localhost:8501
```

---

# 🔄 AI Workflow

1. Upload Resume
2. Parse Resume
3. AI Resume Analysis
4. Search Jobs
5. Calculate Match Scores
6. Rank Jobs
7. Generate Personalized Cover Letter

---

# 📸 Screenshots

Add screenshots here.

- Dashboard
- Resume Upload
- Resume Analysis
- Job Matches
- AI Agent Workflow
- Cover Letter Generator

---

# 🚀 Roadmap

### ✅ Completed

- Resume Parsing
- AI Resume Analysis
- Job Matching
- LangGraph Agent Workflow
- AI Cover Letter Generator

### 🔜 Planned

- ChromaDB RAG
- Real Job APIs (RemoteOK, Adzuna)
- Browser Automation (Playwright)
- Automatic Job Applications
- Daily Email Alerts
- Multi-Agent Collaboration
- Interview Preparation Agent
- LinkedIn Job Integration

---

# 🌟 Why This Project?

This project showcases modern **Agentic AI** development by integrating autonomous AI workflows, resume intelligence, job recommendation systems, and LLM-powered content generation into a single production-ready application.

It demonstrates practical experience with:

- Agentic AI
- LangGraph
- LLM Integration
- Prompt Engineering
- Workflow Automation
- AI Product Development

---

# 📄 License

Licensed under the MIT License.

---

# 👨‍💻 Author

## Hafiz Abi Zaid

**Python Backend Developer • FastAPI • Agentic AI**

📧 **hafizabizaid@gmail.com**

🌐 **https://github.com/abizaid24**

---

<div align="center">

### ⭐ If you found this project useful, consider giving it a Star!

Building intelligent AI applications with Python, LangGraph & LLMs.

</div>
