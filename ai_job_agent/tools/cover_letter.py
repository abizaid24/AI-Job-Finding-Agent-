import requests
from config import MISTRAL_API_KEY, MISTRAL_MODEL, MISTRAL_API_URL


TONE_INSTRUCTIONS = {
    "Professional": "formal and polished — suitable for a corporate environment",
    "Enthusiastic": "energetic and passionate — show genuine excitement for the role",
    "Concise": "brief and to the point — under 200 words, no fluff"
}


def generate_cover_letter(
    resume_data: dict,
    job: dict,
    api_key: str = None,
    your_name: str = "",
    tone: str = "Professional"
) -> str:
    """
    Generate a personalized cover letter using Mistral.
    Returns the cover letter as a plain string.
    """
    key = api_key or MISTRAL_API_KEY
    if not key:
        raise ValueError("Mistral API key missing")

    name = your_name or resume_data.get("name", "")
    tone_desc = TONE_INSTRUCTIONS.get(tone, TONE_INSTRUCTIONS["Professional"])
    skills_str = ", ".join(resume_data.get("skills", [])[:12])
    matched_str = ", ".join(job.get("matched_skills", []))

    prompt = f"""Write a cover letter for this job application.

APPLICANT
Name: {name}
Current Role: {resume_data.get("current_role", "Software Developer")}
Experience: {resume_data.get("experience_years", 0)} years
Key Skills: {skills_str}
Education: {resume_data.get("education", "")}

JOB
Title: {job["title"]}
Company: {job["company"]}
Location: {job.get("location", "Remote")}
Required Skills: {", ".join(job.get("required_skills", []))}
Matched Skills (skills the applicant already has): {matched_str}
Description: {job.get("description", "")}

TONE: {tone_desc}

INSTRUCTIONS:
- Do NOT start with "I am writing to express my interest..."
- Open with something specific that grabs attention — mention the company or role directly
- Highlight 2–3 specific skills or achievements that are directly relevant to THIS job
- Keep it under 300 words (unless tone is Concise, then under 200)
- End with a confident call to action
- Make it feel human-written, not like a template
- Output only the cover letter text — no subject line, no "Subject:", nothing extra"""

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MISTRAL_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.75,   # little higher for more natural writing
        "max_tokens": 700
    }

    resp = requests.post(MISTRAL_API_URL, headers=headers, json=payload, timeout=40)
    resp.raise_for_status()

    return resp.json()["choices"][0]["message"]["content"].strip()
