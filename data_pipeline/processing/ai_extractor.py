import json

import httpx
from pydantic import ValidationError

from ..config import get_pipeline_settings


def extract_json_supported(text: str, schema: type) -> object | None:
    settings = get_pipeline_settings()
    if not settings.openrouter_api_key:
        return None
    prompt = (
        "Extract only facts explicitly supported by the source text below. "
        "Never infer missing identities or email addresses. Return null for missing fields. "
        "Preserve evidence snippets and source URLs. "
        f"Source text:\n{text[:12000]}"
    )
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openrouter_api_key}"},
                json={
                    "model": settings.openrouter_model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return schema.model_validate_json(content)
    except (httpx.HTTPError, KeyError, json.JSONDecodeError, ValidationError):
        return None
