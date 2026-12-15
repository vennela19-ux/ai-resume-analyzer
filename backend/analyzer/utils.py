import os
import re
import json
import urllib.request

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import SKILLS

# Different spellings that mean the same skill
ALIASES = {"reactjs": "react", "natural language processing": "nlp",
           "problem-solving": "problem solving", "oop": "object-oriented programming"}


def extract_text_from_pdf(file) -> str:
    reader = PdfReader(file)
    return "\n".join((page.extract_text() or "") for page in reader.pages).strip()


def extract_skills(text: str) -> list:
    """Find known skills in text using whole-word matching."""
    text = text.lower()
    found = set()
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, text):
            found.add(ALIASES.get(skill, skill))
    return sorted(found)


def text_similarity(a: str, b: str) -> float:
    """TF-IDF + cosine similarity between resume and job description (0-1)."""
    if not a.strip() or not b.strip():
        return 0.0
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform([a, b])
    return float(cosine_similarity(matrix[0], matrix[1])[0][0])


def match_resume(resume_text: str, jd_text: str) -> dict:
    resume_skills = set(extract_skills(resume_text))
    jd_skills = set(extract_skills(jd_text))
    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)

    skill_score = (len(matched) / len(jd_skills)) if jd_skills else 0.0
    sim_score = text_similarity(resume_text, jd_text)
    # Weighted final score: 70% skills overlap + 30% overall text similarity
    final = round((0.7 * skill_score + 0.3 * sim_score) * 100, 1)

    return {
        "match_score": final,
        "skill_match_percent": round(skill_score * 100, 1),
        "text_similarity_percent": round(sim_score * 100, 1),
        "resume_skills": sorted(resume_skills),
        "job_skills": sorted(jd_skills),
        "matched_skills": matched,
        "missing_skills": missing,
    }


def llm_suggestions(resume_text: str, jd_text: str, missing: list) -> str:
    """Optional: ask Claude for improvement tips. Needs ANTHROPIC_API_KEY env variable.
    Falls back to a rule-based tip when no key is set, so the project always works."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        if missing:
            return ("Add these skills to your resume if you have them: " + ", ".join(missing) +
                    ". Mention them in your projects or experience bullets with measurable results.")
        return "Great match! Quantify your achievements (numbers, percentages) to stand out."

    prompt = (
        "You are a career coach. Compare this resume with the job description and give 4 short, "
        "specific bullet-point suggestions to improve the resume. Do not invent experience.\n\n"
        f"Missing skills detected: {', '.join(missing) or 'none'}\n\n"
        f"RESUME:\n{resume_text[:4000]}\n\nJOB DESCRIPTION:\n{jd_text[:3000]}"
    )
    body = json.dumps({
        "model": os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
        "max_tokens": 600,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body, method="POST",
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        return "".join(b.get("text", "") for b in data.get("content", []))
    except Exception as e:  # network / key errors should not break the app
        return f"(AI suggestions unavailable: {e})"
