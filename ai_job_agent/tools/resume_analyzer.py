import json
import requests
from config import MISTRAL_API_KEY, MISTRAL_MODEL, MISTRAL_API_URL, MAX_RESUME_CHARS


def analyze_resume(resume_text: str, api_key: str = None) -> dict:
    """
    Send resume text to Mistral and get back structured JSON with
    skills, experience, education etc.
    """
    key = api_key or MISTRAL_API_KEY
    if not key:
        raise ValueError("Mistral API key not found. Set MISTRAL_API_KEY in .env")

    # trim if too long — saves tokens and avoids timeouts
    trimmed = resume_text[:MAX_RESUME_CHARS]

    prompt = f"""You are a professional resume parser. Carefully read this resume and extract the following details.

RESUME:
{trimmed}

Return ONLY a valid JSON object with these exact keys (no markdown, no explanation):
{{
    "name": "candidate full name",
    "email": "email or null",
    "phone": "phone or null",
    "skills": ["Python", "SQL", "etc — list every technical skill you find"],
    "experience_years": 3,
    "current_role": "most recent job title",
    "education": "highest degree and field e.g. BSc Computer Science",
    "suitable_job_titles": ["3 to 5 job titles this person should apply to"],
    "summary": "One sentence professional summary of this candidate"
}}

Rules:
- skills must be an array of strings, include ALL tools, languages, frameworks found
- experience_years must be a number (integer)
- If something is missing from the resume, use null
- Return ONLY the JSON, nothing else"""

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MISTRAL_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,   # low temp = more consistent JSON output
        "max_tokens": 1000
    }

    resp = requests.post(MISTRAL_API_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()

    raw = resp.json()["choices"][0]["message"]["content"].strip()

    # strip markdown code fences if model added them
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1])   # drop first and last line

    return json.loads(raw)
