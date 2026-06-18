"""
AI Job Application Agent
========================
Upload resume → AI analyzes it → finds matching jobs → writes cover letters.
"""

import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).parent))

from config import MISTRAL_API_KEY, DEFAULT_MIN_SCORE, DEFAULT_MAX_JOBS
from tools.resume_parser import extract_text_from_pdf
from tools.resume_analyzer import analyze_resume
from tools.job_search import load_sample_jobs
from tools.matcher import rank_jobs
from tools.cover_letter import generate_cover_letter
from agents.job_agent import run_job_agent
from utils.helpers import score_color, score_label, skill_chips_html


# ─── Page setup ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Job Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* ── General ── */
    html, body, [class*="css"] { font-family: 'Inter', 'Segoe UI', sans-serif; }
    .block-container { padding-top: 1.5rem; padding-bottom: 3rem; }
    h1, h2, h3 { color: #0f172a; }

    /* ── Top banner ── */
    .page-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: -0.5px;
    }
    .page-sub {
        color: #64748b;
        font-size: 1.05rem;
        margin-top: -0.4rem;
    }

    /* ── Stat cards ── */
    .stat-wrap {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        border-radius: 14px;
        padding: 1.1rem 1rem;
        text-align: center;
        color: white;
        box-shadow: 0 4px 14px rgba(99,102,241,0.25);
    }
    .stat-num { font-size: 2rem; font-weight: 700; line-height: 1; }
    .stat-lbl { font-size: 0.78rem; opacity: 0.85; margin-top: 2px; }
    .stat-ico { font-size: 1.4rem; }

    /* ── Job card ── */
    .job-card {
        border: 1.5px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 0.8rem;
        background: #fff;
        transition: border-color 0.15s, box-shadow 0.15s;
    }
    .job-card:hover {
        border-color: #6366f1;
        box-shadow: 0 4px 18px rgba(99,102,241,0.1);
    }
    .job-title { font-size: 1.05rem; font-weight: 700; color: #0f172a; }
    .job-meta  { font-size: 0.82rem; color: #64748b; margin-top: 3px; }

    /* ── Score pill ── */
    .score-pill {
        display: inline-block;
        font-size: 0.9rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
    }

    /* ── Steps on home ── */
    .step-card {
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem;
        height: 100%;
        background: #fafafa;
    }
    .step-num {
        font-size: 1.6rem;
        margin-bottom: 0.3rem;
    }
    .step-title { font-weight: 700; color: #1e293b; font-size: 0.95rem; }
    .step-desc  { color: #64748b; font-size: 0.82rem; margin-top: 4px; }

    /* ── Buttons ── */
    .stButton > button {
        background: #6366f1 !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.45rem 1.2rem !important;
        transition: background 0.2s !important;
    }
    .stButton > button:hover {
        background: #4f46e5 !important;
    }

    /* ── Misc ── */
    #MainMenu { visibility: hidden; }
    footer     { visibility: hidden; }
    .stTabs [data-baseweb="tab"] { font-weight: 600; font-size: 0.92rem; }
</style>
""", unsafe_allow_html=True)


# ─── Session state init ───────────────────────────────────────────────────────

def _init():
    defaults = {
        "resume_text": None,
        "resume_data": None,
        "scored_jobs": [],
        "cover_letter": "",
        "cl_job_idx": 0,
        "api_key": MISTRAL_API_KEY,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()


# ─── Sidebar ──────────────────────────────────────────────────────────────────

def sidebar():
    with st.sidebar:
        st.markdown("## 🤖 AI Job Agent")
        st.caption("Powered by Mistral AI + LangGraph")

        st.divider()

        # API key input (so people can change it without editing config.py)
        st.subheader("🔑 API Key")
        entered_key = st.text_input(
            "Mistral API Key",
            value=st.session_state.api_key,
            type="password",
            help="Get yours at console.mistral.ai"
        )
        if entered_key:
            st.session_state.api_key = entered_key

        st.divider()

        st.subheader("⚙️ Filters")
        min_score = st.slider("Min Match Score (%)", 0, 100, DEFAULT_MIN_SCORE, 5)
        max_jobs  = st.slider("Max Results", 5, 18, DEFAULT_MAX_JOBS, 1)

        st.divider()

        # quick resume snapshot
        if st.session_state.resume_data:
            d = st.session_state.resume_data
            st.subheader("👤 Your Profile")
            st.write(f"**{d.get('name', '—')}**")
            st.caption(d.get("current_role", ""))
            st.caption(f"🕐 {d.get('experience_years', 0)} yrs exp")

            skills = d.get("skills", [])
            if skills:
                chips = " ".join([
                    f'<span style="background:#ede9fe;color:#6d28d9;border-radius:999px;'
                    f'padding:2px 8px;font-size:0.72rem;margin:2px;display:inline-block;">'
                    f'{s}</span>' for s in skills[:10]
                ])
                st.markdown(chips, unsafe_allow_html=True)
                if len(skills) > 10:
                    st.caption(f"+ {len(skills)-10} more")

    return min_score, max_jobs


# ─── Tab: Home ────────────────────────────────────────────────────────────────

def tab_home():
    st.markdown('<div class="page-title">🤖 AI Job Application Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Upload your resume → AI finds the best jobs → writes your cover letters</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Stat cards
    cols = st.columns(4)
    stats = [
        ("📄", "Resume Loaded",    "✓" if st.session_state.resume_data else "—"),
        ("💼", "Jobs Analyzed",    str(len(st.session_state.scored_jobs)) if st.session_state.scored_jobs else "—"),
        ("🎯", "Top Match",        f"{st.session_state.scored_jobs[0]['score']}%" if st.session_state.scored_jobs else "—"),
        ("✉️", "Cover Letters",   "1" if st.session_state.cover_letter else "—"),
    ]
    for col, (ico, lbl, val) in zip(cols, stats):
        col.markdown(f"""
        <div class="stat-wrap">
            <div class="stat-ico">{ico}</div>
            <div class="stat-num">{val}</div>
            <div class="stat-lbl">{lbl}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### How it works")

    steps = [
        ("1️⃣", "Upload Resume",     "Drop your PDF resume and the AI will extract every skill, role, and detail automatically."),
        ("2️⃣", "Analyze Skills",    "Mistral reads your resume and builds a profile — skills, experience years, and suitable roles."),
        ("3️⃣", "Find Matches",      "Jobs are scored and ranked by how well they fit YOUR specific background. See what's missing too."),
        ("4️⃣", "Cover Letter",      "Click any job and get a personalized, non-generic cover letter in under 10 seconds."),
    ]
    s_cols = st.columns(4)
    for col, (num, title, desc) in zip(s_cols, steps):
        col.markdown(f"""
        <div class="step-card">
            <div class="step-num">{num}</div>
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    # quick-start guide
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("🚀 Quick Start Guide"):
        st.markdown("""
**Step 1 — Go to the 📄 Resume tab**  
Upload your PDF and click *Analyze Resume*. Takes about 5 seconds.

**Step 2 — Go to the 💼 Jobs tab**  
Click *Find Jobs*. Jobs are scored from 0–100% based on your skills and experience.

**Step 3 — Go to the ✉️ Cover Letter tab**  
Pick any job from the dropdown and generate a personalized cover letter.

**Step 4 — 🤖 Auto Mode (optional)**  
Use *Run AI Agent* in the Jobs tab to run all steps automatically in one shot using the LangGraph pipeline.
        """)


# ─── Tab: Resume ──────────────────────────────────────────────────────────────

def tab_resume():
    st.header("📄 Resume Analyzer")

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.subheader("Upload Your Resume")
        pdf_file = st.file_uploader("PDF format only", type=["pdf"])

        if pdf_file:
            with st.spinner("Extracting text from PDF..."):
                text = extract_text_from_pdf(pdf_file)
                st.session_state.resume_text = text
            st.success(f"✅ Parsed {len(text.split())} words from your resume")

            with st.expander("Preview extracted text"):
                preview = text[:1200] + ("\n\n[... truncated ...]" if len(text) > 1200 else "")
                st.text(preview)

            if st.button("🔍 Analyze with Mistral AI", use_container_width=True):
                if not st.session_state.api_key:
                    st.error("Add your Mistral API key in the sidebar first.")
                else:
                    with st.spinner("Mistral is reading your resume... ⚡"):
                        try:
                            data = analyze_resume(st.session_state.resume_text, st.session_state.api_key)
                            st.session_state.resume_data = data
                            # clear previous job results when resume changes
                            st.session_state.scored_jobs = []
                            st.session_state.cover_letter = ""
                            st.success("✅ Analysis complete!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Analysis failed: {e}")

    with right:
        if st.session_state.resume_data:
            d = st.session_state.resume_data
            st.subheader("Analysis Results")

            # Skills
            skills = d.get("skills", [])
            if skills:
                st.markdown("**🛠️ Skills Found**")
                st.markdown(skill_chips_html(skills), unsafe_allow_html=True)
                st.markdown("")

            col1, col2 = st.columns(2)
            col1.metric("Experience", f"{d.get('experience_years', 0)} years")
            col2.metric("Role", d.get("current_role", "—")[:20])

            edu = d.get("education")
            if edu:
                st.write(f"**🎓 Education:** {edu}")

            summary = d.get("summary")
            if summary:
                st.info(f"💡 {summary}")

            suitable = d.get("suitable_job_titles", [])
            if suitable:
                st.write("**🎯 Best suited for:**")
                for t in suitable:
                    st.write(f"&nbsp;&nbsp;• {t}")
        else:
            st.info("Upload and analyze your resume to see results here.")


# ─── Tab: Jobs ────────────────────────────────────────────────────────────────

def tab_jobs(min_score, max_jobs):
    st.header("💼 Job Matches")

    if not st.session_state.resume_data:
        st.info("👆 Analyze your resume first (📄 Resume tab)")
        return

    c1, c2, c3 = st.columns([2, 1, 1])

    with c2:
        if st.button("🔍 Find Jobs", use_container_width=True):
            with st.spinner("Matching jobs to your profile..."):
                all_jobs = load_sample_jobs()
                ranked   = rank_jobs(st.session_state.resume_data, all_jobs, min_score)
                st.session_state.scored_jobs = ranked[:max_jobs]
            st.rerun()

    with c3:
        if st.button("🤖 Run AI Agent", use_container_width=True, help="Run full LangGraph pipeline"):
            if not st.session_state.api_key:
                st.error("API key required")
            else:
                with st.spinner("Running LangGraph agent... (this does everything in one go)"):
                    try:
                        result = run_job_agent(
                            st.session_state.resume_text,
                            st.session_state.api_key,
                            min_score=min_score
                        )
                        st.session_state.resume_data  = result["resume_data"]
                        st.session_state.scored_jobs  = result["scored_jobs"][:max_jobs]
                        st.session_state.cover_letter = result["cover_letter"]
                        st.success(f"Agent done! {result['status']}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Agent error: {e}")

    with c1:
        if st.session_state.scored_jobs:
            st.caption(f"Showing **{len(st.session_state.scored_jobs)}** jobs with ≥{min_score}% match")

    # ── Job list ──
    if not st.session_state.scored_jobs:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("Click **Find Jobs** above to see matches for your resume.")
        return

    for i, job in enumerate(st.session_state.scored_jobs):
        score = job["score"]
        color = score_color(score)
        label = score_label(score)

        with st.container():
            st.markdown(f'<div class="job-card">', unsafe_allow_html=True)

            top_left, top_right = st.columns([5, 2])

            with top_left:
                st.markdown(f'<div class="job-title">{job["title"]}</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="job-meta">🏢 {job["company"]} &nbsp;|&nbsp; '
                    f'📍 {job.get("location","Remote")} &nbsp;|&nbsp; '
                    f'💰 {job.get("salary","—")} &nbsp;|&nbsp; '
                    f'🕐 {job.get("experience","")}</div>',
                    unsafe_allow_html=True
                )

                # matched vs missing chips
                matched  = job.get("matched_skills", [])
                missing  = job.get("missing_skills", [])

                st.markdown("<br>", unsafe_allow_html=True)
                if matched:
                    st.markdown(
                        "<span style='font-size:0.78rem;color:#64748b;'>✅ You have: </span>" +
                        skill_chips_html(matched[:6]),
                        unsafe_allow_html=True
                    )
                if missing:
                    st.markdown(
                        "<span style='font-size:0.78rem;color:#64748b;'>📚 Missing: </span>" +
                        skill_chips_html(missing[:4]),
                        unsafe_allow_html=True
                    )

            with top_right:
                st.markdown(
                    f'<div style="text-align:center;padding-top:0.5rem;">'
                    f'<div style="font-size:2rem;font-weight:800;color:{color};">{score}%</div>'
                    f'<div style="font-size:0.78rem;color:#64748b;">{label}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                if st.button("✉️ Cover Letter", key=f"cl_btn_{i}", use_container_width=True):
                    st.session_state.cl_job_idx = i

            st.progress(score / 100)
            st.markdown("</div>", unsafe_allow_html=True)


# ─── Tab: Cover Letter ────────────────────────────────────────────────────────

def tab_cover_letter():
    st.header("✉️ Cover Letter Generator")

    if not st.session_state.resume_data:
        st.info("👆 Analyze your resume first")
        return
    if not st.session_state.scored_jobs:
        st.info("👆 Find job matches first (💼 Jobs tab)")
        return

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.subheader("Configure")

        job_labels = [
            f"{j['title']} @ {j['company']}  ({j['score']}%)"
            for j in st.session_state.scored_jobs
        ]
        selected_idx = st.selectbox(
            "Choose a job",
            range(len(job_labels)),
            format_func=lambda i: job_labels[i],
            index=min(st.session_state.cl_job_idx, len(job_labels) - 1)
        )

        job = st.session_state.scored_jobs[selected_idx]

        st.markdown("---")

        # quick job summary
        st.markdown(f"**{job['title']}** at {job['company']}")
        st.caption(f"📍 {job.get('location','Remote')} · 🎯 {job['score']}% match")
        matched = job.get("matched_skills", [])
        if matched:
            st.markdown(skill_chips_html(matched[:6]), unsafe_allow_html=True)

        st.markdown("---")

        your_name = st.text_input("Your Name", placeholder="e.g. Ahmed Raza", value=st.session_state.resume_data.get("name", ""))
        tone      = st.radio("Tone", ["Professional", "Enthusiastic", "Concise"], horizontal=True)

        generate_btn = st.button("🚀 Generate Cover Letter", use_container_width=True)

        if generate_btn:
            if not st.session_state.api_key:
                st.error("Add your Mistral API key in the sidebar")
            else:
                with st.spinner("Writing your cover letter... ✍️"):
                    try:
                        letter = generate_cover_letter(
                            st.session_state.resume_data,
                            job,
                            st.session_state.api_key,
                            your_name=your_name,
                            tone=tone
                        )
                        st.session_state.cover_letter = letter
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed: {e}")

    with right:
        st.subheader("Result")

        if st.session_state.cover_letter:
            edited = st.text_area(
                "Edit before downloading",
                st.session_state.cover_letter,
                height=430
            )

            dl_col, regen_col = st.columns(2)
            dl_col.download_button(
                "📥 Download .txt",
                edited,
                file_name=f"cover_letter_{job['title'].replace(' ', '_')}.txt",
                use_container_width=True
            )
            if regen_col.button("🔄 Regenerate", use_container_width=True):
                st.session_state.cover_letter = ""
                st.rerun()

            # word count
            words = len(edited.split())
            st.caption(f"📝 {words} words")
        else:
            st.markdown(
                '<div style="height:430px;border:2px dashed #e2e8f0;border-radius:12px;'
                'display:flex;align-items:center;justify-content:center;color:#94a3b8;">'
                '<div style="text-align:center;">'
                '<div style="font-size:2.5rem;">✉️</div>'
                '<div>Your cover letter will appear here</div>'
                '</div></div>',
                unsafe_allow_html=True
            )


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    min_score, max_jobs = sidebar()

    home_tab, resume_tab, jobs_tab, cl_tab = st.tabs([
        "🏠 Home",
        "📄 Resume",
        "💼 Jobs",
        "✉️ Cover Letter"
    ])

    with home_tab:
        tab_home()

    with resume_tab:
        tab_resume()

    with jobs_tab:
        tab_jobs(min_score, max_jobs)

    with cl_tab:
        tab_cover_letter()


if __name__ == "__main__":
    main()
