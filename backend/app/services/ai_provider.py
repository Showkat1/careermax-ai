from ..config import settings

def generate_text(prompt: str, fallback: str):
    order = [p.strip().lower() for p in settings.ai_provider_order.split(",")]
    errors = []
    for provider in order:
        try:
            if provider == "openai" and settings.openai_api_key:
                from openai import OpenAI
                client = OpenAI(api_key=settings.openai_api_key, timeout=15, max_retries=0)
                r = client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[
                        {"role":"system","content":"You are a careful career coach. Never invent candidate experience."},
                        {"role":"user","content":prompt}],
                    temperature=0.3)
                if r.choices[0].message.content:
                    return r.choices[0].message.content.strip(), "openai"
            if provider == "gemini" and settings.gemini_api_key:
                from google import genai
                client = genai.Client(api_key=settings.gemini_api_key)
                r = client.models.generate_content(model=settings.gemini_model, contents=prompt)
                if r.text:
                    return r.text.strip(), "gemini"
        except Exception as exc:
            errors.append(provider + ": " + type(exc).__name__)
    return fallback, ("demo" if not errors else "fallback: " + "; ".join(errors))
