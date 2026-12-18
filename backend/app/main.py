from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
import re
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import init_db, record_event
from .schemas import JobRequest, QuestionRequest, QuestionBatchRequest, EvaluateRequest, CTCRequest, ReportRequest
from .agents.jobmax import analyze as job_analyze
from .agents.interviewiq import question, evaluate
from .agents.ctcmax import analyze as ctc_analyze
from .orchestrator import report

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="CareerMax AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"name":"CareerMax AI","version":"1.0.0","docs":"/docs"}

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/api/jobmax/analyze")
def jobmax(req: JobRequest):
    result = job_analyze(req.candidate, req.job_title, req.job_description); record_event("jobmax"); return result

@app.post("/api/interviewiq/question")
def interview_question(req: QuestionRequest):
    result = question(req.target_role, req.focus_skill, req.difficulty); record_event("interview_question"); return result

@app.post("/api/interviewiq/questions")
def interview_questions(req: QuestionBatchRequest):
    from .agents.jobmax import extract
    focus_areas = extract(req.job_description)
    scenario_areas = [
        "architecture and design decisions",
        "troubleshooting and incident response",
        "security and risk management",
        "scalability, availability, and reliability",
        "cost optimization and operational excellence",
        "stakeholder communication and technical leadership",
        "migration planning and implementation",
        "monitoring, alerting, and root-cause analysis",
        "automation and infrastructure as code",
        "disaster recovery and business continuity",
    ]
    # Keep the JD's explicit skills first, then add role-relevant scenarios.
    areas = list(dict.fromkeys(focus_areas + scenario_areas))
    questions = []
    seen = set()
    for area in areas:
        item = question(
            req.target_role,
            area,
            req.difficulty,
            req.job_description,
        )
        normalized = " ".join(item["question"].lower().split())
        if normalized in seen:
            continue
        seen.add(normalized)
        item["id"] = str(uuid4())
        questions.append(item)
        if len(questions) >= req.count:
            break

    return {
        "agent": "InterviewIQ",
        "target_role": req.target_role,
        "job_description_based": True,
        "count": len(questions),
        "requested_count": req.count,
        "questions": questions,
    }

@app.post("/api/interviewiq/evaluate")
def interview_evaluate(req: EvaluateRequest):
    result = evaluate(req.target_role, req.question, req.answer, req.focus_skill); record_event("interview_evaluation"); return result

@app.post("/api/ctcmax/analyze")
def ctcmax(req: CTCRequest):
    result = ctc_analyze(req.current_ctc_lpa, req.offered_ctc_lpa, req.offered_fixed_lpa, req.offered_variable_lpa, req.target_ctc_lpa, req.currency); record_event("ctcmax"); return result

@app.post("/api/career/report")
def career_report(req: ReportRequest):
    result = report(req); record_event("career_report"); return result


@app.post("/api/resume/upload")
async def upload_resume(file: UploadFile = File(...)):
    filename = file.filename or "resume"
    suffix = Path(filename).suffix.lower()
    if suffix not in {".pdf", ".docx", ".txt"}:
        raise HTTPException(status_code=400, detail="Upload a PDF, DOCX, or TXT resume.")
    data = await file.read()
    if not data or len(data) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File is empty or larger than 10 MB.")
    resume_text = ""
    try:
        if suffix == ".pdf":
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(data))
            resume_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif suffix == ".docx":
            from docx import Document
            import io
            doc = Document(io.BytesIO(data))
            resume_text = "\n".join(p.text for p in doc.paragraphs)
            for table in doc.tables:
                resume_text += "\n" + "\n".join(" | ".join(c.text for c in row.cells) for row in table.rows)
        else:
            resume_text = data.decode("utf-8", errors="replace")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read resume: {exc}")
    if len(resume_text.strip()) < 30:
        raise HTTPException(status_code=400, detail="No readable text found. If this is a scanned PDF, run OCR and upload a searchable PDF.")
    resume_id = str(uuid4())
    (UPLOAD_DIR / f"{resume_id}{suffix}").write_bytes(data)
    record_event("resume_upload")
    return {"resume_id": resume_id, "filename": filename, "resume_text": resume_text, "characters": len(resume_text)}

@app.delete("/api/resume/{resume_id}")
def delete_resume(resume_id: str):
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", resume_id):
        raise HTTPException(status_code=400, detail="Invalid resume ID.")
    matches = list(UPLOAD_DIR.glob(f"{resume_id}.*"))
    if not matches:
        raise HTTPException(status_code=404, detail="Resume not found or already deleted.")
    for path in matches:
        path.unlink(missing_ok=True)
    record_event("resume_delete")
    return {"status": "deleted"}

@app.post("/api/ats/score")
def ats_score(req: JobRequest):
    # Use a curated technical vocabulary so the score focuses on job-relevant
    # skills rather than generic JD words such as "team" or "experience".
    from .agents.jobmax import TERMS, extract
    resume_source = (req.candidate.resume_text + " " + " ".join(req.candidate.skills)).lower()
    jd_source = req.job_description.lower()
    required = sorted(skill for skill in TERMS if re.search(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", jd_source))
    matched = [skill for skill in required if re.search(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", resume_source)]
    missing = [skill for skill in required if skill not in matched]
    score = round((len(matched) / max(1, len(required))) * 100)
    evidence = [{"requirement": skill, "status": "evidenced", "source": "Candidate-provided resume or skills"} for skill in matched]
    evidence += [{"requirement": skill, "status": "not_found", "source": "No supporting evidence found in supplied profile"} for skill in missing]
    return {"ats_score": score, "matched_keywords": matched, "missing_keywords": missing,
            "keyword_coverage": f"{len(matched)} of {len(required)}", "required_skill_count": len(required),
            "evidence_graph": evidence,
            "score_method": "Matched curated technical skills divided by detected technical skills in the job description.",
            "note": "Estimated technical keyword coverage only; this is not an employer ATS score or a hiring prediction."}
