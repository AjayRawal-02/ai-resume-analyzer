import streamlit as st
from utils import (
    load_skills,
    load_jobs,
    extract_text_from_pdf,
    extract_skills,
    semantic_score,
    role_scores,
    missing_skills,
)

st.set_page_config(page_title="Universal AI Resume Analyzer", layout="wide")

st.title("🤖 Universal AI Resume Analyzer")
st.write("Auto role detection • JD match • ATS score • Multi-role ranking")

skills_db = load_skills()
jobs_db = load_jobs()

# ===== Resume Upload =====
resume_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

# ===== JD INPUT MODE =====
st.subheader("Job Description Input")

jd_mode = st.radio(
    "Choose JD input method:",
    ["Paste text", "Upload PDF"]
)

jd_text = ""

if jd_mode == "Paste text":
    jd_text = st.text_area(
        "Paste Job Description here",
        height=200,
        placeholder="Paste job description..."
    )

elif jd_mode == "Upload PDF":
    jd_file = st.file_uploader("Upload Job Description PDF", type=["pdf"])
    if jd_file:
        jd_text = extract_text_from_pdf(jd_file)

# ===== ANALYSIS =====
if resume_file:
    resume_text = extract_text_from_pdf(resume_file)
    resume_skills = extract_skills(resume_text, skills_db)

    st.subheader("✅ Detected Skills")
    if resume_skills:
        st.write(", ".join(resume_skills))
    else:
        st.write("No known skills detected")

    # AUTO ROLE DETECTION
    scores = role_scores(resume_text, jobs_db)
    sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    st.subheader("🎯 Top Matching Roles")
    for role, score in sorted_roles[:5]:
        st.write(f"{role}: {round(score*100,2)}%")

    best_role = sorted_roles[0][0]
    best_score = sorted_roles[0][1]

    st.subheader("🏆 Best Role Match")
    st.progress(min(best_score, 1.0))
    st.write(f"Best role: **{best_role}** ({round(best_score*100,2)}%)")

    job_skills = jobs_db[best_role]
    missing = missing_skills(resume_skills, job_skills)

    st.subheader("❌ Missing Skills for Best Role")
    if missing:
        st.write(", ".join(missing))
    else:
        st.write("No major skill gaps")

    # ===== ATS SCORE =====
    if jd_text:
        ats = semantic_score(resume_text, jd_text)

        st.subheader("📄 ATS Match Score (Resume vs JD)")
        st.progress(min(ats, 1.0))
        st.write(f"{round(ats*100,2)}% match with job description")

        if ats > 0.8:
            st.success("Strong ATS match")
        elif ats > 0.6:
            st.warning("Moderate ATS match")
        else:
            st.error("Low ATS match")
