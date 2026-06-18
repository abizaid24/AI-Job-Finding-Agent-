import json
from pathlib import Path


DATA_FILE = Path(__file__).parent.parent / "data" / "sample_jobs.json"


def load_sample_jobs() -> list:
    """Load jobs from the local JSON file."""
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def search_jobs_by_skills(skills: list, jobs: list = None) -> list:
    """
    Filter jobs that match at least one of the provided skills.
    If no skills given, returns everything.
    """
    if jobs is None:
        jobs = load_sample_jobs()

    if not skills:
        return jobs

    # normalize for case-insensitive comparison
    skill_set = {s.lower() for s in skills}

    matched = []
    for job in jobs:
        job_skills = {s.lower() for s in job.get("required_skills", [])}
        if job_skills & skill_set:   # intersection — at least one match
            matched.append(job)

    return matched


def search_jobs_by_title(query: str, jobs: list = None) -> list:
    """Simple keyword search across job titles and descriptions."""
    if jobs is None:
        jobs = load_sample_jobs()

    q = query.lower()
    return [
        j for j in jobs
        if q in j["title"].lower() or q in j.get("description", "").lower()
    ]
