from app.agents.interviewiq import question


def test_question_accepts_job_description_context(monkeypatch):
    captured = {}

    def fake_generate(prompt, fallback):
        captured["prompt"] = prompt
        return "How would you design a secure AWS VPC for this workload?", "test-provider"

    monkeypatch.setattr("app.agents.interviewiq.generate_text", fake_generate)
    result = question(
        "AWS Cloud Architect",
        "vpc",
        "intermediate",
        "The role requires AWS VPC, IAM, EC2 and Terraform.",
    )

    assert result["question"].startswith("How would you design")
    assert result["focus_skill"] == "vpc"
    assert "AWS VPC" in captured["prompt"]
    assert "AWS Cloud Architect" in captured["prompt"]


def test_question_uses_fallback_when_provider_returns_empty(monkeypatch):
    monkeypatch.setattr(
        "app.agents.interviewiq.generate_text",
        lambda prompt, fallback: ("", "demo"),
    )
    result = question("Cloud Architect", "security", "intermediate", "Security role")
    assert result["question"]
    assert result["provider"] == "demo"
