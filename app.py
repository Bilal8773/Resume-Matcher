import io
import os
from flask import Flask, render_template, request, jsonify

from utils.resume_parser import extract_text_from_pdf, analyze_structure
from utils.analyzer import compute_match_score, skills_gap_analysis, ats_check, generate_summary

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB upload limit


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    jd_text = request.form.get("job_description", "").strip()
    resume_text = request.form.get("resume_text", "").strip()
    resume_file = request.files.get("resume_file")

    if not jd_text:
        return jsonify({"error": "Please paste a job description."}), 400

    if resume_file and resume_file.filename:
        try:
            file_bytes = resume_file.read()
            resume_text = extract_text_from_pdf(io.BytesIO(file_bytes))
        except Exception as e:
            return jsonify({"error": f"Could not read PDF: {e}"}), 400

    if not resume_text or len(resume_text.strip()) < 30:
        return jsonify({"error": "Please upload a PDF resume or paste your resume text."}), 400

    match_score = compute_match_score(resume_text, jd_text)
    gap = skills_gap_analysis(resume_text, jd_text)
    structure = analyze_structure(resume_text)
    ats = ats_check(structure)
    summary = generate_summary(match_score, ats["ats_score"], gap["coverage_pct"], gap["missing_skills"])

    overall_score = round(match_score * 0.4 + gap["coverage_pct"] * 0.4 + ats["ats_score"] * 0.2, 1)

    return jsonify({
        "overall_score": overall_score,
        "match_score": match_score,
        "ats_score": ats["ats_score"],
        "coverage_pct": gap["coverage_pct"],
        "matched_skills": gap["matched_skills"],
        "missing_skills": gap["missing_skills"],
        "missing_by_category": gap["missing_by_category"],
        "extra_skills": gap["extra_skills"][:15],
        "ats_checks": ats["checks"],
        "structure": structure,
        "action_plan": summary,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
