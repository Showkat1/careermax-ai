import re
from ..schemas import Candidate

TERMS = {"aws","gcp","azure","ec2","s3","vpc","iam","lambda","rds","eks","ecs","terraform","kubernetes","docker","python","linux","oracle","rac","rman","data guard","sql","postgresql","mysql","jenkins","prometheus","cloudwatch","bigquery","vertex ai","machine learning","generative ai","networking","security","git","github","cloud run","gke","architecture"}

def extract(text):
    source = re.sub(r"[^a-z0-9+#./ -]", " ", text.lower())
    return sorted(s for s in TERMS if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", source))

def analyze(candidate: Candidate, job_title: str, jd: str):
    resume_skills = set(extract(candidate.resume_text + " " + " ".join(candidate.skills)))
    required = set(extract(jd))
    matched, gaps = sorted(resume_skills & required), sorted(required - resume_skills)
    score = round(100 * len(matched) / max(len(required), 1)) if required else 0
    suggestions = [f"Add a truthful, specific example demonstrating {s}, if you have used it." for s in gaps[:5]]
    if not suggestions:
        suggestions = ["Quantify achievements with scale, reliability, cost, or performance metrics."]
    return {"agent":"JobMax","job_title":job_title,"fit_score":score,
      "score_note":"Heuristic keyword overlap; not a hiring prediction.",
      "matched_skills":matched,"skill_gaps":gaps,
      "evidence":[{"skill":s,"source":"Candidate-provided resume/skills"} for s in matched],
      "resume_suggestions":suggestions,
      "next_steps":["Prepare a STAR example for " + (matched[0] if matched else "a relevant project"),
                    "Build or document evidence for " + (gaps[0] if gaps else "the role's priorities")]}
