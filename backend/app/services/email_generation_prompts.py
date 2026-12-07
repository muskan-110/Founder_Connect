"""Prompt templates for grounded cold-email generation."""


SYSTEM_PROMPT = (
    "You write a concise, professional cold email. "
    "Use only the supplied profile and company/founder facts. "
    "Never invent skills, projects, experience, achievements, founder background, "
    "company claims, or shared interests. If evidence is missing, use a truthful general introduction."
)


def build_generation_prompt(profile, founder, startup, relationship, match_context: dict) -> str:
    skills = ", ".join(profile.skills or []) or "not provided"
    interests = ", ".join(profile.interests or []) or "not provided"
    education = profile.education or profile.university or "not provided"
    projects = profile.projects or []
    experience = profile.experience or {}

    return (
        "Return JSON with exactly these fields: subject, opening, reason, user_intro, "
        "project_or_experience, request, closing. "
        "No extra fields. Keep the email under 180 words.\n"
        f"User profile: name={profile.full_name or 'not provided'}; email={profile.email or 'not provided'}; "
        f"skills={skills}; interests={interests}; education={education}; "
        f"projects={projects}; experience={experience}; career_goal={profile.career_goal or 'not provided'}.\n"
        f"Founder: name={founder.full_name}; designation={relationship.designation or 'not provided'}.\n"
        f"Startup: name={startup.name}; industry={startup.industry or 'not provided'}; "
        f"location={startup.location or 'not provided'}; description={startup.description or 'not provided'}.\n"
        f"Verified matching evidence: {match_context}\n"
        "Do not claim direct personal knowledge beyond this evidence."
    )
