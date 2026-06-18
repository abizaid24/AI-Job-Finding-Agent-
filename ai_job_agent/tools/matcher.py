def calculate_match_score(resume_data: dict, job: dict) -> dict:
    """
    Score how well a resume matches a job.
    
    Scoring breakdown:
      - 70% → skill match  (how many required skills the person has)
      - 30% → experience   (does experience meet the minimum?)
    
    Returns a dict with score, matched_skills, and missing_skills.
    """
    resume_skills = {s.lower() for s in resume_data.get("skills", [])}
    job_skills = {s.lower() for s in job.get("required_skills", [])}

    if not job_skills:
        return {"score": 50, "matched_skills": [], "missing_skills": []}

    matched_lower = resume_skills & job_skills
    missing_lower = job_skills - resume_skills

    # Skill score (max 70 points)
    skill_ratio = len(matched_lower) / len(job_skills)
    skill_score = round(skill_ratio * 70)

    # Experience score (max 30 points)
    required_exp = job.get("min_experience", 0)
    user_exp = resume_data.get("experience_years", 0) or 0
    if required_exp == 0:
        exp_score = 30
    elif user_exp >= required_exp:
        exp_score = 30
    else:
        exp_score = round((user_exp / required_exp) * 30)

    total_score = min(skill_score + exp_score, 100)

    # rebuild with original casing for display
    resume_skill_list = resume_data.get("skills", [])
    job_skill_list = job.get("required_skills", [])

    matched_display = [s for s in resume_skill_list if s.lower() in matched_lower]
    missing_display = [s for s in job_skill_list if s.lower() in missing_lower]

    return {
        "score": total_score,
        "matched_skills": matched_display,
        "missing_skills": missing_display,
    }


def rank_jobs(resume_data: dict, jobs: list, min_score: int = 0) -> list:
    """Score and sort all jobs, optionally filtering by minimum score."""
    results = []
    for job in jobs:
        score_data = calculate_match_score(resume_data, job)
        if score_data["score"] >= min_score:
            results.append({**job, **score_data})

    results.sort(key=lambda x: x["score"], reverse=True)
    return results
