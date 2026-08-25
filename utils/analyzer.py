"""
Core analysis engine: semantic-style match scoring (TF-IDF + cosine),
skills-gap detection against a curated taxonomy, and an ATS formatting
checklist with actionable suggestions.
"""
import json
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(BASE_DIR, "skills_db.json")) as f:
    SKILLS_DB = json.load(f)

# flat lookup: skill phrase -> category
ALL_SKILLS = {}
for category, skills in SKILLS_DB.items():
    for s in skills:
        ALL_SKILLS[s.lower()] = category


def _normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s+#./-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _find_skills(text: str) -> set:
    norm = " " + _normalize(text) + " "
    found = set()
    for skill in ALL_SKILLS:
        # word-boundary-ish match, handles multi-word phrases and things like "c++"
        pattern = " " + re.escape(skill) + " "
        if pattern in norm or norm.startswith(skill + " ") or norm.endswith(" " + skill):
            found.add(skill)
    return found


def compute_match_score(resume_text: str, jd_text: str) -> float:
    """TF-IDF cosine similarity between resume and job description, 0-100."""
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    try:
        tfidf = vectorizer.fit_transform([resume_text, jd_text])
        score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    except ValueError:
        score = 0.0
    return round(float(score) * 100, 1)


def skills_gap_analysis(resume_text: str, jd_text: str) -> dict:
    resume_skills = _find_skills(resume_text)
    jd_skills = _find_skills(jd_text)

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)
    extra = sorted(resume_skills - jd_skills)

    coverage = round(len(matched) / len(jd_skills) * 100, 1) if jd_skills else 100.0

    # group missing skills by category for a cleaner UI
    missing_by_category = {}
    for skill in missing:
        cat = ALL_SKILLS[skill]
        missing_by_category.setdefault(cat, []).append(skill)

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "missing_by_category": missing_by_category,
        "extra_skills": extra,
        "jd_skills_total": len(jd_skills),
        "coverage_pct": coverage,
    }


def ats_check(structure: dict) -> dict:
    """Turn structural signals into a checklist with pass/fail + suggestions."""
    checks = []

    checks.append({
        "label": "Contact email present",
        "passed": structure["has_email"],
        "tip": "Add a professional email address near the top of your resume."
    })
    checks.append({
        "label": "Phone number present",
        "passed": structure["has_phone"],
        "tip": "Add a phone number so recruiters can reach you directly."
    })
    checks.append({
        "label": "LinkedIn profile linked",
        "passed": structure["has_linkedin"],
        "tip": "Add your LinkedIn URL — most recruiters check it before responding."
    })
    checks.append({
        "label": "GitHub / portfolio linked",
        "passed": structure["has_github"],
        "tip": "Link your GitHub — for AI/ML/dev roles this is often checked before your resume."
    })
    checks.append({
        "label": "Clear section headers (Experience, Skills, Education...)",
        "passed": len(structure["sections_found"]) >= 3,
        "tip": "Use standard section headers like 'Experience', 'Skills', 'Education' — ATS parsers rely on these."
    })
    checks.append({
        "label": "Uses bullet points",
        "passed": structure["bullet_count"] >= 3,
        "tip": "Convert dense paragraphs into bullet points starting with action verbs (Built, Led, Designed...)."
    })
    checks.append({
        "label": "Appropriate length (250-900 words)",
        "passed": 250 <= structure["word_count"] <= 900,
        "tip": ("Your resume looks too short — add more detail on projects and impact."
                if structure["word_count"] < 250 else
                "Your resume looks long — tighten it to 1 page (or 2 max) by cutting less relevant detail.")
    })

    passed_count = sum(1 for c in checks if c["passed"])
    ats_score = round(passed_count / len(checks) * 100, 1)

    return {"checks": checks, "ats_score": ats_score}


def generate_summary(match_score: float, ats_score: float, coverage_pct: float, missing_skills: list) -> list:
    """Human-readable action plan, ordered by impact."""
    actions = []

    if coverage_pct < 50:
        actions.append(
            f"Your resume covers only {coverage_pct}% of the skills this job asks for — "
            f"this is the single biggest gap. Prioritize adding the missing skills below (only ones you genuinely have)."
        )
    elif coverage_pct < 80:
        actions.append(
            f"You cover {coverage_pct}% of the required skills. A few targeted additions could push this much higher."
        )
    else:
        actions.append(f"Strong skill coverage at {coverage_pct}% — your resume is well aligned with this JD.")

    if missing_skills:
        top_missing = ", ".join(missing_skills[:6])
        actions.append(f"Consider weaving in (if true): {top_missing}.")

    if match_score < 40:
        actions.append("Overall text similarity to the JD is low — mirror more of the JD's own terminology and phrasing where accurate.")

    if ats_score < 70:
        actions.append("Your formatting has ATS red flags — fix the failed checklist items so parsers don't drop your info.")

    actions.append("Quantify achievements with numbers (%, $, time saved, users, scale) wherever possible — this matters more than keyword stuffing.")

    return actions
