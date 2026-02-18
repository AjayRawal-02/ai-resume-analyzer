import streamlit as st
from utils import (
    load_skills,
    load_jobs,
    extract_text_from_pdf,
    extract_skills,
    match_score,
    missing_skills,
)

st.set_page_config(page_title="AI Resume Analyzer", layout="centered")

st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and see job match, skills & gaps")

skills_db = load_skills()
jobs_db = load_jobs()

job_role = st.selectbox("Select target job role", list(jobs_db.keys()))
uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

if uploaded_file:
    with st.spinner("Analyzing resume..."):
        resume_text = extract_text_from_pdf(uploaded_file)
        resume_skills = extract_skills(resume_text, skills_db)
        job_skills = jobs_db[job_role]

        score = match_score(resume_text, job_skills)
        score_percent = round(score * 100, 2)

        missing = missing_skills(resume_skills, job_skills)

    st.success("Analysis complete ✅")

    st.subheader("📊 Job Match Score")
    st.progress(min(score, 1.0))
    st.write(f"**{score_percent}% match for {job_role}**")

    st.subheader("✅ Skills Found")
    if resume_skills:
        st.write(", ".join(resume_skills))
    else:
        st.write("No known skills detected")

    st.subheader("❌ Missing Skills")
    if missing:
        st.write(", ".join(missing))
    else:
        st.write("No major skill gaps")

    st.subheader("💡 Suggestions")
    if score_percent > 80:
        st.write("Strong match. Resume well aligned.")
    elif score_percent > 60:
        st.write("Good match. Add missing skills to improve.")
    else:
        st.write("Low match. Consider adding key skills/projects.")
