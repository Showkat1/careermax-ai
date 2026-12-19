from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Any

import streamlit as st

# Streamlit Cloud secrets are exposed through st.secrets, not automatically as
# environment variables. Populate the environment before importing app config.
try:
    for key in ("OPENAI_API_KEY", "OPENAI_MODEL", "GEMINI_API_KEY", "GEMINI_MODEL", "AI_PROVIDER_ORDER", "DATABASE_URL"):
        value = st.secrets.get(key)
        if value is not None and str(value).strip():
            os.environ[key] = str(value)
except Exception:
    # Local development without a secrets.toml file is supported.
    pass

from backend.app.config import settings
from backend.app.database import init_db, record_event
from backend.app.schemas import Candidate, JobRequest, QuestionBatchRequest, EvaluateRequest, CTCRequest, ReportRequest
from backend.app.agents.jobmax import analyze as jobmax_analyze
from backend.app.agents.interviewiq import question as interview_question, evaluate as interview_evaluate
from backend.app.agents.ctcmax import analyze as ctcmax_analyze
from backend.app.orchestrator import report as build_report

ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="CareerMax AI", page_icon="🎯", layout="wide")

# Initialize the SQLite event table once per Streamlit process.
try:
    init_db()
except Exception as exc:
    st.warning(f"Database initialization issue: {type(exc).__name__}: {exc}")

st.title("🎯 CareerMax AI")
st.caption("Your multi-agent career intelligence platform — JobMax · InterviewIQ · CTCMax")

with st.sidebar:
    st.header("Candidate profile")
    candidate_name = st.text_input("Name", value="Candidate")
    target_role = st.text_input("Target role", value="Cloud Architect")
    years = st.number_input("Years of experience", min_value=0.0, max_value=60.0, value=0.0, step=0.5)
    skills_text = st.text_area("Skills (comma-separated)", placeholder="AWS, GCP, Python, Terraform, Oracle")
    uploaded = st.file_uploader("Upload resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])

    resume_text = st.text_area("Resume text", height=220, placeholder="Paste your resume text here, or upload a document above.")
    if uploaded is not None:
        try:
            raw = uploaded.getvalue()
            suffix = Path(uploaded.name).suffix.lower()
            if suffix == ".pdf":
                from pypdf import PdfReader
                resume_text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(raw)).pages)
            elif suffix == ".docx":
                from docx import Document
                doc = Document(io.BytesIO(raw))
                resume_text = "\n".join(p.text for p in doc.paragraphs)
                for table in doc.tables:
                    resume_text += "\n" + "\n".join(" | ".join(cell.text for cell in row.cells) for row in table.rows)
            else:
                resume_text = raw.decode("utf-8", errors="replace")
            st.success(f"Read {len(resume_text)} characters from {uploaded.name}")
        except Exception as exc:
            st.error(f"Could not read the resume: {exc}")

    candidate = Candidate(
        name=candidate_name.strip() or "Candidate",
        target_role=target_role.strip() or "Target role",
        years_experience=years,
        skills=[s.strip() for s in skills_text.split(",") if s.strip()],
        resume_text=resume_text,
    )

    st.divider()
    provider_ready = bool(settings.openai_api_key or settings.gemini_api_key)
    st.caption("AI provider: OpenAI/Gemini configured" if provider_ready else "AI provider: Demo fallback mode (no API key configured)")


tab_job, tab_interview, tab_ctc, tab_report = st.tabs(["🧭 JobMax", "🎤 InterviewIQ", "💰 CTCMax", "📊 Career Success Report"])

with tab_job:
    st.subheader("Resume and job-description analysis")
    job_title = st.text_input("Job title", value=target_role, key="job_title")
    jd = st.text_area("Paste job description", height=220, key="job_jd", placeholder="Paste the complete job description (at least 20 characters).")
    if st.button("Analyze with JobMax", type="primary", key="job_analyze"):
        if len(jd.strip()) < 20:
            st.error("Please provide a job description of at least 20 characters.")
        elif not resume_text.strip() and not candidate.skills:
            st.error("Add resume text or candidate skills in the sidebar first.")
        else:
            result = jobmax_analyze(candidate, job_title, jd)
            record_event("jobmax")
            st.session_state["jobmax_result"] = result
            st.session_state["active_jd"] = jd
            st.session_state["active_job_title"] = job_title
    result = st.session_state.get("jobmax_result")
    if result:
        c1, c2, c3 = st.columns(3)
        c1.metric("Estimated skill fit", f"{result['fit_score']}%")
        c2.metric("Matched skills", len(result["matched_skills"]))
        c3.metric("Potential skill gaps", len(result["skill_gaps"]))
        st.caption(result["score_note"])
        left, right = st.columns(2)
        with left:
            st.markdown("**Matched skills**")
            st.write(result["matched_skills"] or ["No matching skills detected"])
        with right:
            st.markdown("**Potential gaps**")
            st.write(result["skill_gaps"] or ["No gaps detected by the keyword model"])
        st.markdown("**Evidence found in supplied profile**")
        st.dataframe(result["evidence"], use_container_width=True, hide_index=True)
        st.markdown("**Resume recommendations**")
        for item in result["resume_suggestions"]:
            st.write("• " + item)
        st.markdown("**Next steps**")
        for item in result["next_steps"]:
            st.write("• " + item)

        jd_for_ats = st.session_state.get("active_jd", "")
        if st.button("Calculate estimated ATS keyword coverage", key="ats_score"):
            from backend.app.agents.jobmax import TERMS, extract
            source = (candidate.resume_text + " " + " ".join(candidate.skills)).lower()
            required = extract(jd_for_ats)
            matched = [s for s in required if s in extract(source)]
            missing = [s for s in required if s not in matched]
            score = round(len(matched) / max(1, len(required)) * 100)
            st.session_state["ats_result"] = {
                "Estimated technical keyword coverage": f"{score}%",
                "Matched keywords": ", ".join(matched) or "None detected",
                "Missing keywords": ", ".join(missing) or "None detected",
                "Method": "Matched curated technical terms divided by detected technical terms in the job description.",
                "Limitation": "This is not an employer ATS score or a hiring prediction.",
            }
        if st.session_state.get("ats_result"):
            st.json(st.session_state["ats_result"])

with tab_interview:
    st.subheader("Personalized interview practice")
    interview_jd = st.text_area("Job description for question generation", value=st.session_state.get("active_jd", ""), height=180, key="interview_jd")
    col1, col2 = st.columns(2)
    with col1:
        q_count = st.selectbox("Number of questions", [3, 5, 10, 15], index=1)
    with col2:
        difficulty = st.selectbox("Difficulty", ["beginner", "intermediate", "advanced"], index=1)
    if st.button("Generate interview question bank", type="primary", key="generate_questions"):
        if len(interview_jd.strip()) < 20:
            st.error("Enter a job description of at least 20 characters to generate relevant questions.")
        else:
            from backend.app.agents.jobmax import extract
            areas = list(dict.fromkeys(extract(interview_jd) + [
                "architecture and design decisions", "troubleshooting and incident response",
                "security and risk management", "scalability, availability, and reliability",
                "cost optimization and operational excellence", "stakeholder communication and technical leadership",
                "migration planning and implementation", "monitoring and root-cause analysis",
                "automation and infrastructure as code", "disaster recovery and business continuity",
            ]))
            questions: list[dict[str, Any]] = []
            seen: set[str] = set()
            for area in areas:
                item = interview_question(candidate.target_role, area, difficulty, interview_jd)
                normalized = " ".join(item["question"].lower().split())
                if normalized not in seen:
                    seen.add(normalized)
                    questions.append(item)
                if len(questions) >= q_count:
                    break
            st.session_state["question_bank"] = questions
            st.session_state["interview_jd_saved"] = interview_jd
            record_event("interview_question_bank")
    bank = st.session_state.get("question_bank", [])
    if bank:
        st.markdown(f"**Question bank: {len(bank)} questions**")
        selected_index = st.selectbox("Choose a question", list(range(len(bank))), format_func=lambda i: f"Question {i+1}: {bank[i]['focus_skill']}")
        selected_q = bank[selected_index]
        st.info(selected_q["question"])
        st.caption(f"Focus: {selected_q['focus_skill']} · Difficulty: {selected_q['difficulty']} · Provider: {selected_q['provider']}")
        answer = st.text_area("Your answer", height=180, key=f"answer_{selected_index}", placeholder="Structure your answer using Situation, Task, Action and Result.")
        if st.button("Evaluate my answer", type="primary", key="evaluate_answer"):
            if len(answer.strip()) < 10:
                st.error("Please write at least 10 characters before evaluation.")
            else:
                evaluation = interview_evaluate(candidate.target_role, selected_q["question"], answer, selected_q["focus_skill"])
                record_event("interview_evaluation")
                st.session_state["evaluation_result"] = evaluation
        if st.session_state.get("evaluation_result"):
            ev = st.session_state["evaluation_result"]
            st.metric("Coaching signal", f"{ev['score']}/100")
            st.caption(ev["score_note"])
            st.write("**Strengths:**", ", ".join(ev["strengths"]))
            st.write("**Areas to improve:**", ", ".join(ev["improvement_areas"]))
            st.write(ev["feedback"])
            st.write("**Suggested answer structure**")
            st.code(ev["sample_structure"])

with tab_ctc:
    st.subheader("Compensation and offer analysis")
    c1, c2 = st.columns(2)
    with c1:
        current_ctc = st.number_input("Current CTC (LPA)", min_value=0.1, value=5.5, step=0.5)
        offered_ctc = st.number_input("Offered CTC (LPA)", min_value=0.1, value=12.0, step=0.5)
        target_ctc = st.number_input("Target CTC (LPA, optional)", min_value=0.0, value=20.0, step=0.5)
    with c2:
        fixed_ctc = st.number_input("Offered fixed pay (LPA, optional; 0 = derive)", min_value=0.0, value=0.0, step=0.5)
        variable_ctc = st.number_input("Offered variable pay (LPA)", min_value=0.0, value=0.0, step=0.5)
        currency = st.selectbox("Currency", ["INR", "USD", "GBP", "EUR"])
    if st.button("Analyze compensation", type="primary", key="ctc_analyze"):
        if fixed_ctc + variable_ctc > offered_ctc and fixed_ctc > 0:
            st.error("Fixed plus variable pay cannot exceed offered CTC.")
        else:
            result = ctcmax_analyze(current_ctc, offered_ctc, fixed_ctc or None, variable_ctc, target_ctc or None, currency)
            record_event("ctcmax")
            st.session_state["ctc_result"] = result
    comp = st.session_state.get("ctc_result")
    if comp:
        m1, m2, m3 = st.columns(3)
        m1.metric("Offered CTC", f"{comp['offered_ctc_lpa']} LPA")
        m2.metric("Increase", f"{comp['hike_percentage']}%")
        m3.metric("Gap to target", f"{comp['gap_to_target_lpa']} LPA")
        st.write(f"Fixed: {comp['offered_fixed_lpa']} LPA · Variable: {comp['offered_variable_lpa']} LPA · Fixed share: {comp['fixed_share_percentage']}%")
        st.markdown("**Negotiation guidance**")
        for item in comp["negotiation_guidance"]:
            st.write("• " + item)
        st.caption(comp["note"])

with tab_report:
    st.subheader("Unified career success report")
    report_jd = st.text_area("Job description", value=st.session_state.get("active_jd", ""), height=160, key="report_jd")
    r1, r2 = st.columns(2)
    with r1:
        report_job = st.text_input("Report job title", value=target_role, key="report_job")
        report_current = st.number_input("Current CTC for report (LPA; 0 to skip)", min_value=0.0, value=0.0, step=0.5)
    with r2:
        report_question = st.text_input("Interview question (optional)", value="")
        report_offered = st.number_input("Offered CTC for report (LPA; 0 to skip)", min_value=0.0, value=0.0, step=0.5)
    report_answer = st.text_area("Your interview answer (optional)", height=120)
    if st.button("Generate Career Success Report", type="primary", key="build_report"):
        if len(report_jd.strip()) < 20:
            st.error("Enter a job description of at least 20 characters.")
        else:
            payload = ReportRequest(
                candidate=candidate,
                job_title=report_job,
                job_description=report_jd,
                interview_question=report_question,
                interview_answer=report_answer,
                current_ctc_lpa=report_current or None,
                offered_ctc_lpa=report_offered or None,
            )
            result = build_report(payload)
            record_event("career_report")
            st.session_state["career_report"] = result
    report_result = st.session_state.get("career_report")
    if report_result:
        st.success(report_result["title"])
        st.write(f"Candidate: **{report_result['candidate']}** · Target role: **{report_result['target_role']}**")
        st.markdown("### JobMax")
        st.json(report_result["jobmax"])
        st.markdown("### InterviewIQ")
        st.json(report_result["interviewiq"])
        st.markdown("### CTCMax")
        st.json(report_result["ctcmax"])
        st.markdown("### Orchestration summary")
        for item in report_result["orchestration_summary"]:
            st.write("• " + item)
        st.caption(report_result["disclaimer"])
        st.download_button("Download report as JSON", data=__import__("json").dumps(report_result, indent=2), file_name="careermax-career-success-report.json", mime="application/json")

st.divider()
st.caption("CareerMax AI · Recommendations are advisory. Skill evidence is limited to information supplied by the candidate.")
