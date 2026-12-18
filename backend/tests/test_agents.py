from app.schemas import Candidate
from app.agents.jobmax import analyze
from app.agents.interviewiq import evaluate
from app.agents.ctcmax import analyze as ctc

def test_jobmax():
    c = Candidate(skills=["AWS","Terraform"], resume_text="AWS Terraform")
    r = analyze(c,"Cloud Architect","AWS Terraform Kubernetes Python")
    assert r["fit_score"] > 0 and "kubernetes" in r["skill_gaps"]

def test_interview_feedback():
    r = evaluate("Cloud Architect","Question","In a project I designed and implemented a solution because it improved results by 20%.","AWS")
    assert 0 <= r["score"] <= 100 and r["feedback"]

def test_ctc_hike():
    assert ctc(6,22,19,3,25)["hike_percentage"] == 266.7
