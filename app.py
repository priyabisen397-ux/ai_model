
import os
import sys
import json
import uuid
import joblib
import importlib.util

from io import BytesIO
from pathlib import Path

import fitz
import numpy as np

from docx import Document
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT = Path(__file__).resolve().parent

MATCHING_MODULE = PROJECT / "matching_engine_v3_3.py"

DETECTOR_MODEL = (
    PROJECT /
    "v4_final_demo_model.joblib"
)

REPORT_DIR = PROJECT / "reports" / "api"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# ============================================================
# LOAD MATCHING ENGINE V3.3
# ============================================================

if not MATCHING_MODULE.exists():
    raise FileNotFoundError(f"Matching module not found: {MATCHING_MODULE}")

spec = importlib.util.spec_from_file_location(
    "matching_engine_v3_3",
    MATCHING_MODULE
)

matching_engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = matching_engine
spec.loader.exec_module(matching_engine)


# ============================================================
# LOAD AI/HUMAN DETECTOR V4
# ============================================================

if not DETECTOR_MODEL.exists():
    raise FileNotFoundError(f"Detector model not found: {DETECTOR_MODEL}")

detector = joblib.load(DETECTOR_MODEL)

if not hasattr(detector, "predict_proba"):
    raise TypeError("AI detector must support predict_proba().")

if not hasattr(detector, "classes_"):
    raise ValueError("Cannot identify AI detector classes.")

detector_classes = list(detector.classes_)

class_map = {
    str(label).strip().lower(): index
    for index, label in enumerate(detector_classes)
}

if "ai" not in class_map or "human" not in class_map:
    raise ValueError(f"Unexpected detector classes: {detector_classes}")


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Resume Analysis and Job Matching API",
    description=(
        "Resume job matching, skill gap analysis, "
        "candidate suitability and experimental AI content detection."
    ),
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this before production deployment
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ============================================================
# RESUME TEXT EXTRACTION
# ============================================================

def extract_resume_text(filename, file_bytes):

    extension = Path(filename).suffix.lower()

    try:
        if extension == ".pdf":

            pdf = fitz.open(
                stream=file_bytes,
                filetype="pdf"
            )

            text = "\n".join(
                page.get_text() for page in pdf
            )

            pdf.close()

        elif extension == ".docx":

            document = Document(BytesIO(file_bytes))

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
            ]

            # Also extract text from DOCX tables
            for table in document.tables:
                for row in table.rows:
                    paragraphs.append(
                        " | ".join(cell.text for cell in row.cells)
                    )

            text = "\n".join(paragraphs)

        else:
            raise HTTPException(
                status_code=400,
                detail="Only PDF and DOCX files are supported."
            )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Resume extraction failed: {str(error)}"
        )

    if len(text.strip()) < 30:
        raise HTTPException(
            status_code=422,
            detail=(
                "Not enough readable text found. "
                "Scanned PDFs may require OCR."
            )
        )

    return text


# ============================================================
# AI/HUMAN DETECTION
# ============================================================

def detect_ai_content(resume_text):

    probabilities = detector.predict_proba([resume_text])[0]

    ai_probability = float(probabilities[class_map["ai"]]) * 100
    human_probability = float(probabilities[class_map["human"]]) * 100

    if 40 <= ai_probability <= 60:
        prediction = "Uncertain"
    elif ai_probability > 60:
        prediction = "AI-generated"
    else:
        prediction = "Human-written"

    return {
        "ai_probability": round(ai_probability, 2),
        "human_probability": round(human_probability, 2),
        "prediction": prediction,
        "note": (
            "Experimental prediction only. It is not proof of authorship "
            "and must not be used as the sole reason for rejecting a candidate."
        )
    }


# ============================================================
# JOB MATCHING
# ============================================================

def match_job(resume_text, job_description):

    return matching_engine.analyze_resume(
        resume_text,
        job_description
    )


# ============================================================
# SKILL GAP ANALYSIS
# ============================================================

def build_skill_gap(matching_result):

    skill_gap = {}

    for section_name, section_data in matching_result.get(
        "sections", {}
    ).items():

        if not isinstance(section_data, dict):
            continue

        matched = []
        missing = []
        verification = []

        for item in section_data.get("skills", []):

            if not isinstance(item, dict):
                continue

            name = item.get(
                "skill",
                item.get("name", "Unknown")
            )

            status = str(item.get("status", "")).upper().strip()

            skill_info = {
                "skill": name,
                "status": status
            }

            if status in ["DEMONSTRATED", "LISTED"]:
                matched.append(skill_info)

            elif status == "MISSING":
                missing.append(name)

            elif status in [
                "NEEDS VERIFICATION",
                "MENTIONED"
            ]:
                verification.append(skill_info)

        skill_gap[section_name] = {
            "coverage": section_data.get("coverage", 0),
            "matched_skills": matched,
            "missing_skills": missing,
            "skills_needing_verification": verification
        }

    return skill_gap


# ============================================================
# SUITABILITY ANALYSIS
# ============================================================

def get_suitability(overall_match):

    score = float(overall_match)

    if score >= 80:
        label = "Highly Suitable"
        recommendation = "Strong alignment with the job requirements."

    elif score >= 60:
        label = "Suitable"
        recommendation = "Good alignment with the job requirements."

    elif score >= 40:
        label = "Partially Suitable"
        recommendation = "Some important job requirements need improvement."

    else:
        label = "Low Suitability"
        recommendation = "The resume currently has limited alignment with this job."

    return {
        "suitability_percentage": round(score, 2),
        "suitability_label": label,
        "recommendation": recommendation,
        "thresholds": {
            "80-100": "Highly Suitable",
            "60-79.99": "Suitable",
            "40-59.99": "Partially Suitable",
            "0-39.99": "Low Suitability"
        },
        "note": (
            "Project-defined guidance bands, not validated hiring thresholds. "
            "Do not use as an automatic hiring decision."
        )
    }


# ============================================================
# COMPLETE ANALYSIS
# ============================================================

def run_analysis(resume_text, job_description):

    if not job_description or len(job_description.strip()) < 20:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid job description."
        )

    matching_result = match_job(
        resume_text,
        job_description
    )

    overall_match = matching_result.get("overall_match", 0)

    skill_gap = build_skill_gap(matching_result)

    suitability = get_suitability(overall_match)

    return {
        "job_matching": matching_result,
        "skill_gap_analysis": skill_gap,
        "candidate_suitability": suitability
    }


# ============================================================
# REPORT SAVING
# ============================================================

def save_report(report):

    report_id = str(uuid.uuid4())

    report_path = REPORT_DIR / f"{report_id}.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=lambda value: (
                value.item() if isinstance(value, np.generic)
                else str(value)
            )
        )

    return report_id


# ============================================================
# COMMON UPLOAD ANALYSIS
# ============================================================

async def process_upload(resume, job_description):

    filename = resume.filename or ""

    if Path(filename).suffix.lower() not in [".pdf", ".docx"]:
        raise HTTPException(
            status_code=400,
            detail="Upload a PDF or DOCX resume."
        )

    file_bytes = await resume.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded resume is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Resume file exceeds the 10 MB limit."
        )

    resume_text = extract_resume_text(
        filename,
        file_bytes
    )

    analysis = run_analysis(
        resume_text,
        job_description
    )

    return analysis


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/")
def home():

    return {
        "project": "AI Resume Analysis and Job Matching System",
        "status": "running",
        "matching_engine": "V3.3",
        "ai_detector": "V4",
        "documentation": "/docs"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "matching_engine": "loaded",
        "ai_detector": "loaded",
        "detector_classes": detector_classes
    }


# ============================================================
# COMPLETE ANALYSIS ENDPOINT

# ============================================================
# COMPLETE REPORT FORMATTER
# ============================================================

def build_api_report(analysis, report_type, ai_detection=None):
    from report_formatter import build_complete_report

    source = {
        **analysis,
        "report_id": "pending",
        "ai_detection": ai_detection or {},
        "disclaimer": (
            "AI authorship prediction is experimental, not proof, "
            "and must not be the sole reason for rejecting a candidate."
        )
    }

    report = build_complete_report(source)
    report["report_type"] = report_type

    if report_type == "candidate":
        report.pop("ai_detection", None)
        report["learning_guidance"] = (
            "Focus on missing required skills first, then preferred skills. "
            "Only claim skills you genuinely possess."
        )

    return report


# ============================================================
# GENERAL ANALYSIS ENDPOINT
# ============================================================

@app.post("/analyze")
async def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    filename = resume.filename or ""
    file_bytes = await resume.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413,
                            detail="Resume file exceeds the 10 MB limit.")

    resume_text = extract_resume_text(filename, file_bytes)
    analysis = run_analysis(resume_text, job_description)
    ai_result = detect_ai_content(resume_text)

    report = build_api_report(analysis, "complete", ai_result)

    report_id = save_report(report)
    report["report_id"] = report_id

    return report


# ============================================================
# CANDIDATE ENDPOINT
# AI DETECTION HIDDEN
# ============================================================

@app.post("/candidate/analyze")
async def candidate_analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    analysis = await process_upload(resume, job_description)

    report = build_api_report(analysis, "candidate")

    report_id = save_report(report)
    report["report_id"] = report_id

    return report


# ============================================================
# HR ENDPOINT
# INCLUDES EXPERIMENTAL AI DETECTION
# ============================================================

@app.post("/hr/analyze")
async def hr_analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    filename = resume.filename or ""
    file_bytes = await resume.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Resume file exceeds the 10 MB limit."
        )

    resume_text = extract_resume_text(filename, file_bytes)
    analysis = run_analysis(resume_text, job_description)
    ai_result = detect_ai_content(resume_text)

    report = build_api_report(analysis, "hr", ai_result)

    report_id = save_report(report)
    report["report_id"] = report_id

    return report
