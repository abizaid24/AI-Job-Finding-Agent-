"""
LangGraph Job Agent
-------------------
This is the "brain" that chains all tools together in a graph.

Flow:
  START → analyze_resume → search_jobs → score_jobs → write_cover_letter → END

Each node reads from state, does its work, and returns a partial update.
LangGraph handles passing state between nodes automatically.
"""

from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END

from tools.resume_analyzer import analyze_resume
from tools.job_search import load_sample_jobs
from tools.matcher import rank_jobs
from tools.cover_letter import generate_cover_letter


# ─── State ────────────────────────────────────────────────────────────────────

class JobAgentState(TypedDict):
    resume_text: str
    resume_data: Optional[dict]
    jobs: List[dict]
    scored_jobs: List[dict]
    cover_letter: str
    status: str
    api_key: str
    min_score: int


# ─── Nodes ────────────────────────────────────────────────────────────────────

def analyze_resume_node(state: JobAgentState) -> dict:
    print("[Agent] Analyzing resume...")
    data = analyze_resume(state["resume_text"], state["api_key"])
    return {
        "resume_data": data,
        "status": f"Resume analyzed — found {len(data.get('skills', []))} skills"
    }


def search_jobs_node(state: JobAgentState) -> dict:
    print("[Agent] Loading jobs...")
    jobs = load_sample_jobs()
    return {
        "jobs": jobs,
        "status": f"Loaded {len(jobs)} job listings"
    }


def score_jobs_node(state: JobAgentState) -> dict:
    print("[Agent] Scoring matches...")
    ranked = rank_jobs(state["resume_data"], state["jobs"], min_score=state["min_score"])
    top = ranked[:10]
    return {
        "scored_jobs": top,
        "status": f"Found {len(top)} matches above {state['min_score']}%"
    }


def write_cover_letter_node(state: JobAgentState) -> dict:
    if not state["scored_jobs"]:
        return {"cover_letter": "", "status": "No matches — skipping cover letter"}

    top_job = state["scored_jobs"][0]
    print(f"[Agent] Writing cover letter for: {top_job['title']} at {top_job['company']}")

    letter = generate_cover_letter(
        state["resume_data"],
        top_job,
        state["api_key"]
    )
    return {
        "cover_letter": letter,
        "status": "Done! ✅"
    }


# ─── Build Graph ──────────────────────────────────────────────────────────────

def build_agent():
    graph = StateGraph(JobAgentState)

    graph.add_node("analyze_resume", analyze_resume_node)
    graph.add_node("search_jobs", search_jobs_node)
    graph.add_node("score_jobs", score_jobs_node)
    graph.add_node("write_cover_letter", write_cover_letter_node)

    graph.set_entry_point("analyze_resume")
    graph.add_edge("analyze_resume", "search_jobs")
    graph.add_edge("search_jobs", "score_jobs")
    graph.add_edge("score_jobs", "write_cover_letter")
    graph.add_edge("write_cover_letter", END)

    return graph.compile()


def run_job_agent(resume_text: str, api_key: str, min_score: int = 50) -> dict:
    """
    Run the full agent pipeline in one call.
    Returns the final state with all results.
    """
    agent = build_agent()

    initial = {
        "resume_text": resume_text,
        "resume_data": None,
        "jobs": [],
        "scored_jobs": [],
        "cover_letter": "",
        "status": "Starting...",
        "api_key": api_key,
        "min_score": min_score
    }

    return agent.invoke(initial)
