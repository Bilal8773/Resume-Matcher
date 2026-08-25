"""
Resume parsing utilities.
Extracts raw text from PDF or plain-text resumes and pulls out
lightweight structural signals used later for ATS formatting checks.
"""
import re
import pdfplumber


EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s()]{8,}\d)")
LINKEDIN_RE = re.compile(r"(linkedin\.com/in/[a-zA-Z0-9\-_/]+)", re.IGNORECASE)
GITHUB_RE = re.compile(r"(github\.com/[a-zA-Z0-9\-_/]+)", re.IGNORECASE)

SECTION_HEADERS = [
    "experience", "work experience", "professional experience", "employment",
    "education", "skills", "technical skills", "projects", "certifications",
    "summary", "objective", "profile", "achievements", "publications"
]


def extract_text_from_pdf(file_stream) -> str:
    """Extract text from a PDF file-like object."""
    text_chunks = []
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_chunks.append(page_text)
    return "\n".join(text_chunks)


def analyze_structure(raw_text: str) -> dict:
    """Pull out lightweight structural / ATS-relevant signals from resume text."""
    lower = raw_text.lower()
    lines = [l.strip() for l in raw_text.split("\n") if l.strip()]

    has_email = bool(EMAIL_RE.search(raw_text))
    has_phone = bool(PHONE_RE.search(raw_text))
    has_linkedin = bool(LINKEDIN_RE.search(raw_text))
    has_github = bool(GITHUB_RE.search(raw_text))

    found_sections = [h for h in SECTION_HEADERS if h in lower]
    # dedupe near-duplicate section names (e.g. "experience" and "work experience")
    canonical = set()
    for h in found_sections:
        canonical.add(h.replace("work ", "").replace("professional ", "").replace("technical ", ""))

    bullet_count = sum(1 for l in lines if l.startswith(("•", "-", "*", "●", "▪")))
    word_count = len(raw_text.split())

    # crude "wall of text" detector: very few line breaks relative to word count
    avg_words_per_line = word_count / max(len(lines), 1)

    return {
        "has_email": has_email,
        "has_phone": has_phone,
        "has_linkedin": has_linkedin,
        "has_github": has_github,
        "sections_found": sorted(canonical),
        "bullet_count": bullet_count,
        "word_count": word_count,
        "line_count": len(lines),
        "avg_words_per_line": round(avg_words_per_line, 1),
    }
