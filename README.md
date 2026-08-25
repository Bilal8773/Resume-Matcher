# Resume X-Ray

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Flask-3.1.3-green?style=for-the-badge&logo=flask" alt="Flask" />
  <img src="https://img.shields.io/badge/Scikit--Learn-1.6.1-orange?style=for-the-badge&logo=scikit-learn" alt="scikit-learn" />
</p>

A local, privacy-first resume analysis app that compares a resume against a job description and highlights:

- match strength
- missing skills
- ATS formatting issues
- actionable improvement recommendations

This project is built to run fully offline with no external APIs, no secret keys, and no data leaving your machine.

## Why this project matters

Many applicants submit strong resumes that still miss the role requirements. Resume X-Ray helps bridge that gap by scoring the resume against the job description using classic NLP and retrieval techniques, then explaining exactly what to fix.

## What it does

### 1. Resume-to-job matching
Uses TF-IDF and cosine similarity to measure how closely the resume aligns with the job description.

### 2. Skills gap analysis
Extracts skills from both documents and compares them against a curated taxonomy of 140+ skills across multiple categories.

### 3. ATS diagnostic check
Reviews resume structure and formatting issues such as headings, contact info, bullet density, and section clarity.

### 4. Actionable improvement plan
Generates a prioritized list of changes the user should make to improve their screening odds.

## Tech stack

- Python 3.11+
- Flask
- scikit-learn
- NumPy
- SciPy
- pdfplumber

## Project structure

```text
resume-matcher/
├── app.py                     # Flask server and analysis endpoint
├── requirements.txt          # Python dependencies
├── skills_db.json             # Skill taxonomy used for matching
├── README.md                 # Project documentation
├── sample_data/
│   ├── sample_job_description.txt
│   └── sample_resume.txt
├── static/
│   ├── script.js
│   └── style.css
├── templates/
│   └── index.html
└── utils/
    ├── analyzer.py            # Match, ATS, and gap logic
    └── resume_parser.py       # PDF extraction and structure parsing
```

## Getting started

### Prerequisites

- Python 3.11+
- pip

### Windows (PowerShell)

```powershell
cd F:\Projects\resume-matcher
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

### macOS / Linux

```bash
cd resume-matcher
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

### Run the app

Once the server starts, open:

```text
http://127.0.0.1:5000
```

## Try it immediately

You can test the app without uploading your own files by using the provided examples:

- sample_data/sample_job_description.txt
- sample_data/sample_resume.txt

Paste them into the job description and resume text areas in the web interface.

## Features at a glance

- PDF resume upload support
- Manual resume paste support
- Match scoring for role fit
- Missing-skill highlights
- ATS-style readability checks
- Recommended improvement list

## Notes

- The project is intended for local use and portfolio demonstration.
- Dependencies are pinned for a Python 3.11-compatible environment.
- No API keys are required.

## Future improvements

Ideas for extending the project include:

- sentence-transformer-based semantic matching
- resume rewrite suggestions
- user scan history persistence
- deployment to a web host for public demos

## License

This project is intended for personal, educational, and portfolio use.
