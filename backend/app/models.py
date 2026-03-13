"""Hugging Face inference API helpers."""

from typing import Any, Dict, List

import requests

from app.config import settings


def get_headers() -> Dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if settings.HF_TOKEN:
        headers["Authorization"] = f"Bearer {settings.HF_TOKEN}"
    return headers


def _extract_text(payload: Any) -> str:
    if isinstance(payload, list) and payload:
        first = payload[0]
        if isinstance(first, dict):
            return str(first.get("generated_text", "")).strip()
        return str(first).strip()

    if isinstance(payload, dict):
        if "generated_text" in payload:
            return str(payload["generated_text"]).strip()
        if isinstance(payload.get("choices"), list) and payload["choices"]:
            choice = payload["choices"][0]
            if isinstance(choice, dict):
                message = choice.get("message")
                if isinstance(message, dict) and "content" in message:
                    return str(message["content"]).strip()
                if "text" in choice:
                    return str(choice["text"]).strip()
        if "error" in payload:
            raise RuntimeError(str(payload["error"]))

    return str(payload).strip()


def _candidate_models() -> List[str]:
    return [settings.QA_MODEL, *settings.HF_FALLBACK_MODELS]


def infer_text(prompt: str) -> str:
    errors: List[str] = []

    for model_name in _candidate_models():
        response = requests.post(
            settings.HF_API_BASE_URL,
            headers=get_headers(),
            json={
                "model": model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                "max_tokens": settings.QA_MAX_TOKENS,
                "temperature": 0.2,
            },
            timeout=45,
        )

        if response.ok:
            return _extract_text(response.json())

        try:
            payload = response.json()
        except ValueError:
            payload = response.text

        if response.status_code in {401, 403}:
            raise RuntimeError(
                "Hugging Face token does not have permission for hosted inference. "
                "Create a token with Inference Providers access, then update backend/.env."
            )

        errors.append(f"{model_name}: {response.status_code} {payload}")

        if response.status_code not in {400, 401, 402, 403, 404, 410, 429, 500, 503}:
            response.raise_for_status()

    raise RuntimeError("All Hugging Face models failed: " + " | ".join(errors))


def is_configured() -> bool:
    return bool(settings.HF_TOKEN)
