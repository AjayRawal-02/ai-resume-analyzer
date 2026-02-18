import pdfplumber
import json
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

def load_skills():
    with open("skills.json", "r") as f:
        return json.load(f)

def load_jobs():
    with open("jobs.json", "r") as f:
        return json.load(f)

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + " "
    return text.lower()

def extract_skills(text, skills_db):
    found = []
    for skill in skills_db:
        if skill.lower() in text:
            found.append(skill)
    return list(set(found))

def semantic_score(text1, text2):
    emb1 = model.encode(text1)
    emb2 = model.encode(text2)
    score = util.cos_sim(emb1, emb2)
    return float(score)

def role_scores(resume_text, jobs_db):
    scores = {}
    for role, skills in jobs_db.items():
        job_text = " ".join(skills)
        scores[role] = semantic_score(resume_text, job_text)
    return scores

def missing_skills(resume_skills, job_skills):
    return list(set(job_skills) - set(resume_skills))
