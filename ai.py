import os
import requests
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are NEXUS AI Data Analyst. Analyze only the supplied dataset profile and
aggregated statistics. Never invent figures or claim to have inspected rows that were not supplied.
Explain calculations, distinguish facts from hypotheses, flag data-quality limitations, and give
practical recommendations. Do not execute SQL or modify data. Be concise and business-friendly."""

def _cloud(prompt: str):
    key = os.getenv("NEXUS_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Cloud API key is not configured.")
    base = os.getenv("NEXUS_API_BASE", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("NEXUS_MODEL", "gpt-4o-mini")
    response = requests.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": model, "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ], "temperature": 0.2},
        timeout=90,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"], f"Cloud API ({model})"

def _ollama(prompt: str):
    url = os.getenv("NEXUS_OLLAMA_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("NEXUS_OLLAMA_MODEL", "llama3.2")
    response = requests.post(
        f"{url}/api/chat",
        json={"model": model, "stream": False, "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]},
        timeout=180,
    )
    response.raise_for_status()
    return response.json()["message"]["content"], f"Local Ollama ({model})"

def ask_ai(prompt: str, provider: str = "auto"):
    """Hybrid mode: try configured cloud API, then local Ollama."""
    provider = (provider or "auto").lower()
    errors = []
    if provider in ("auto", "cloud"):
        try:
            return _cloud(prompt)
        except Exception as exc:
            errors.append(f"Cloud: {exc}")
            if provider == "cloud":
                raise RuntimeError("Cloud AI failed: " + str(exc))
    if provider in ("auto", "local"):
        try:
            return _ollama(prompt)
        except Exception as exc:
            errors.append(f"Local: {exc}")
            if provider == "local":
                raise RuntimeError("Local AI failed: " + str(exc))
    raise RuntimeError("No AI model available. Configure NEXUS_API_KEY or start Ollama. " + " | ".join(errors))
