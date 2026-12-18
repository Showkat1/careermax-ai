from .agents.jobmax import analyze
from .agents.interviewiq import question, evaluate
from .agents.ctcmax import analyze as ctc_analyze

def report(payload):
    job = analyze(payload.candidate, payload.job_title, payload.job_description)
    focus = (job["skill_gaps"] or job["matched_skills"] or ["role fundamentals"])[0]
    q = question(payload.candidate.target_role, focus, "intermediate")
    interview = evaluate(payload.candidate.target_role, payload.interview_question or q["question"], payload.interview_answer, focus) if payload.interview_answer.strip() else None
    compensation = ctc_analyze(payload.current_ctc_lpa, payload.offered_ctc_lpa) if payload.current_ctc_lpa and payload.offered_ctc_lpa else None
    return {"title":"Career Success Report","candidate":payload.candidate.name,
      "target_role":payload.candidate.target_role,"jobmax":job,
      "interviewiq":{"recommended_question":q,"evaluation":interview},"ctcmax":compensation,
      "orchestration_summary":[f"JobMax identified {len(job['skill_gaps'])} potential skill gaps.",
        f"InterviewIQ prepared a question focused on {focus}.",
        "CTCMax analysis included." if compensation else "Add current and offered CTC for compensation analysis."],
      "disclaimer":"Advisory report. Verify recommendations and never claim skills or experience you do not have."}
