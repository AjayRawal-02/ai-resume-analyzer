import pdfplumber
import json
from sentence_transformers import SentenceTransformer, util

# load embedding model once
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
            if page.extract_text():
                text += page.extract_text() + " "
    return text.lower()

def extract_skills(text, skills_db):
    found = []
    for skill in skills_db:
        if skill.lower() in text:
            found.append(skill)
    return list(set(found))

def match_score(resume_text, job_skills):
    job_text = " ".join(job_skills)
    emb1 = model.encode(resume_text)
    emb2 = model.encode(job_text)
    score = util.cos_sim(emb1, emb2)
    return float(score)

def missing_skills(resume_skills, job_skills):
    return list(set(job_skills) - set(resume_skills))
