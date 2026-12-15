"""Swappable offline and OpenAI-compatible response adapters."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


def answer_with_model(prompt: str, history: list[dict[str, str]], *, evidence: str,
                      memories: list[str], specialist: str) -> str:
    provider = os.getenv("MODEL_PROVIDER", "fake").lower()
    if provider != "openai":
        if evidence:
            return f"**{specialist}**\n\n{evidence}\n\nThis answer uses the local demo data. Configure an OpenAI-compatible model for a conversational summary."
        if memories:
            return "I can help with company policies, colleagues, arithmetic, or saved memories. I remember: " + "; ".join(memories)
        return "I’m the CreateHQ demo assistant. Ask me about leave, remote work, colleagues, or arithmetic. You can also say ‘remember that …’ to save a fact."

    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return "MODEL_PROVIDER is set to openai, but OPENAI_API_KEY is missing. Add it to your .env file or switch to MODEL_PROVIDER=fake."
    base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    messages = [{"role": "system", "content": (
        "You are a helpful fictional CreateHQ employee assistant. Use provided evidence "
        "for company facts, say when it is insufficient, and never claim an email was sent. "
        f"You are the {specialist}. Evidence: {evidence or '(none)'}. "
        f"User memories: {'; '.join(memories) or '(none)'}"
    )}]
    messages.extend(history[-12:])
    messages.append({"role": "user", "content": prompt})
    payload = json.dumps({"model": model, "messages": messages, "temperature": 0.2}).encode()
    req = urllib.request.Request(f"{base}/chat/completions", data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            data = json.loads(response.read())
        return data["choices"][0]["message"]["content"]
    except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError) as exc:
        return f"The configured model request failed: {exc}. Check your endpoint, key, and model name."
