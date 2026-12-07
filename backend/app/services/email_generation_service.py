"""OpenRouter-backed cold-email generation with a deterministic fallback."""

import httpx
from pydantic import BaseModel, Field, ValidationError

from ..config import get_settings
from ..services.matching_service import score_match
from ..services.email_generation_prompts import SYSTEM_PROMPT, build_generation_prompt


class StructuredEmail(BaseModel):
    subject: str = Field(min_length=1, max_length=500)
    opening: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    user_intro: str = Field(min_length=1)
    project_or_experience: str = Field(min_length=1)
    request: str = Field(min_length=1)
    closing: str = Field(min_length=1)


class EmailGenerationService:
    """Generate grounded drafts using OpenRouter or a local fallback."""

    def generate(self, profile, founder, startup, relationship) -> tuple[StructuredEmail, str]:
        match_context = score_match(profile, startup, founder)
        settings = get_settings()
        if settings.openrouter_api_key:
            try:
                for attempt in range(settings.openrouter_max_retries + 1):
                    try:
                        return self._generate_with_provider(settings, profile, founder, startup, relationship, match_context), "openrouter"
                    except (httpx.TimeoutException, httpx.HTTPStatusError, ValidationError, KeyError, ValueError):
                        if attempt >= settings.openrouter_max_retries:
                            break
            except httpx.RequestError:
                pass
        return self._fallback(profile, founder, startup, match_context), "deterministic_fallback"

    def _generate_with_provider(self, settings, profile, founder, startup, relationship, match_context) -> StructuredEmail:
        prompt = build_generation_prompt(profile, founder, startup, relationship, match_context)
        with httpx.Client(timeout=settings.openrouter_timeout_seconds) as client:
            response = client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openrouter_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.openrouter_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            payload = response.json()
            content = payload["choices"][0]["message"]["content"]
            return StructuredEmail.model_validate_json(content)

    def _fallback(self, profile, founder, startup, match_context: dict) -> StructuredEmail:
        user_name = profile.full_name or "Hello"
        shared_skills = match_context["shared_skills"]
        shared_projects = match_context["shared_experience"]
        reason = (
            f"I am reaching out because {startup.name} is working in {startup.industry or 'your target industry'}, "
            "and this appears relevant to my background."
        )
        project_text = (
            f"My relevant project is {shared_projects[0]}."
            if shared_projects
            else "I have relevant experience to discuss."
        )
        skill_text = f"My skills include {', '.join(shared_skills[:4])}." if shared_skills else "I would value the opportunity to learn more about your work."
        return StructuredEmail(
            subject=f"Conversation about {startup.name}",
            opening=f"Hi {founder.full_name.split()[0]},",
            reason=reason,
            user_intro=f"My name is {user_name}, and {skill_text}",
            project_or_experience=project_text,
            request="Could we find a brief time to discuss any relevant opportunities or conversations?",
            closing="Thank you for your time.\n\nBest regards,\n" + user_name,
        )


def render_email(draft: StructuredEmail) -> str:
    return "\n\n".join((
        draft.opening,
        draft.reason,
        draft.user_intro,
        draft.project_or_experience,
        draft.request,
        draft.closing,
    ))
