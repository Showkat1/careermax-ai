from ..services.ai_provider import generate_text

def question(role, skill, difficulty, job_description=""):
    """Generate one interview question grounded in the supplied job description."""
    jd_context = (job_description or "").strip()[:5000]
    fallback = (
        f"For the {role} position, describe how you would approach {skill} "
        "in a realistic work scenario. Explain your decisions, trade-offs, "
        "risks, and how you would measure the result."
    )
    prompt = f"""Create exactly ONE original, practical {difficulty} interview question.
Target role: {role}
Focus area: {skill}
Job description:
{jd_context if jd_context else "No job description supplied."}

Requirements:
- Base the question on the responsibilities, technologies, and expectations in the job description.
- Ask a concrete technical, architecture, troubleshooting, delivery, or leadership scenario.
- Do not assume the candidate has experience with any technology.
- Do not provide an answer, preamble, or numbering.
- Return only the question."""
    q, provider = generate_text(prompt, fallback)
    if not q or not q.strip():
        q, provider = fallback, "demo"
    return {
        "agent": "InterviewIQ",
        "question": q.strip(),
        "focus_skill": skill,
        "difficulty": difficulty,
        "provider": provider,
    }

def evaluate(role, q, answer, skill):
    words, low = answer.split(), answer.lower()
    signals = {
      "context": any(x in low for x in ["project","environment","business","team","system"]),
      "action": any(x in low for x in ["implemented","designed","configured","built","led","created","resolved"]),
      "reasoning": any(x in low for x in ["because","trade-off","tradeoff","decision","approach","why"]),
      "result": any(x in low for x in ["reduced","improved","increased","achieved","result","%","hours"])}
    score = min(95, 35 + min(len(words),120)//4 + sum(signals.values())*7)
    return {"agent":"InterviewIQ","target_role":role,"focus_skill":skill,"score":score,
      "score_note":"Rule-based coaching signal, not an objective measure of interview performance.",
      "strengths":[k.capitalize() for k,v in signals.items() if v] or ["You provided an initial response."],
      "improvement_areas":[k for k,v in signals.items() if not v] or ["Add precise technical trade-offs and a quantified outcome."],
      "feedback":"Use Situation, Task, Action, Result. Be specific about your contribution and the outcome.",
      "sample_structure":"Situation: ... Task: ... Action: ... Result: ...","word_count":len(words)}
