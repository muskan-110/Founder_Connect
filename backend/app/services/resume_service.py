"""Secure PDF parsing and structured resume extraction."""

import re
import os
import tempfile
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import HTTPException, UploadFile, status
from pydantic import EmailStr
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from ..config import get_settings
from ..schemas.resume import (
    ExperienceItem,
    ProjectItem,
    ResumeProfileExtract,
)


MAX_PAGES = 20
SKILL_TOKENS = (
    "python", "javascript", "typescript", "react", "fastapi", "django",
    "flask", "sql", "postgresql", "mongodb", "docker", "kubernetes",
    "aws", "azure", "gcp", "git", "java", "c++", "node.js",
)
SECTION_HEADINGS = (
    "education", "academic", "experience", "professional experience",
    "work experience", "employment", "projects", "selected projects",
    "project experience", "certifications", "licenses", "skills",
    "technical skills", "summary", "professional summary", "profile",
    "interests", "awards", "publications", "achievements", "volunteering",
    "leadership", "contact", "objective", "career objective", "languages",
)
EXPERIENCE_ROLE_TERMS = (
    "engineer", "developer", "manager", "analyst", "intern", "founder",
    "consultant", "designer", "scientist", "director", "specialist",
    "associate", "lead", "architect", "officer", "executive", "professor",
    "researcher", "teacher", "accountant",
)
DATE_RANGE_PATTERN = re.compile(
    r"\b(?:(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|"
    r"nov(?:ember)?|dec(?:ember)?)\.?\s+)?(?:19|20)\d{2}"
    r"\s*(?:[-–—]|to)\s*(?:(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|"
    r"apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|"
    r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?\s+)?"
    r"(?:(?:19|20)\d{2}|present|current|now)\b",
    re.I,
)
EXPLICIT_TECH_PATTERN = re.compile(
    r"^(?:technologies|technology|tech(?: stack)?|tools(?: used)?|built with)"
    r"\s*[:\-]\s*(.+)$",
    re.I,
)
CERTIFICATION_MARKER_PATTERN = re.compile(
    r"\b(?:certified|certification|certificate|aws|azure|google|microsoft|"
    r"oracle|cisco|comptia|pmp|cfa|cpa|cissp|ccna|scrum master)\b",
    re.I,
)


class ResumeParseError(Exception):
    """Raised when a resume cannot be parsed safely."""


def get_resume_storage_root() -> Path:
    settings = get_settings()
    root = Path(settings.resume_storage_dir)
    if not root.is_absolute():
        root = Path(__file__).resolve().parents[3] / root
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def get_safe_user_resume_dir(auth_user_id: UUID) -> Path:
    root = get_resume_storage_root()
    user_dir = (root / str(auth_user_id)).resolve()
    if user_dir.parent != root:
        raise HTTPException(status_code=500, detail="Invalid private resume storage path")
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir


def resolve_safe_resume_path(path_value: str | None) -> Path | None:
    if not path_value:
        return None
    root = get_resume_storage_root()
    try:
        path = Path(path_value).resolve()
        path.relative_to(root)
    except (OSError, ValueError):
        return None
    return path


def remove_safe_resume(path_value: str | None) -> bool:
    path = resolve_safe_resume_path(path_value)
    if not path:
        return False
    try:
        if path.is_file() or path.is_symlink():
            path.unlink()
            return True
    except FileNotFoundError:
        return False
    except OSError:
        raise HTTPException(status_code=500, detail="Stored resume could not be removed")
    return False


def extract_pdf_text(content: bytes) -> str:
    if not content.startswith(b"%PDF"):
        raise ResumeParseError("The uploaded file is not a valid PDF")
    try:
        from io import BytesIO
        reader = PdfReader(BytesIO(content))
        if len(reader.pages) > MAX_PAGES:
            raise ResumeParseError("PDF exceeds the 20-page limit")
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except PdfReadError as exc:
        raise ResumeParseError("PDF could not be read") from exc
    except (OSError, ValueError) as exc:
        raise ResumeParseError("PDF extraction failed") from exc
    normalized = re.sub(r"[ \t]+", " ", text)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()
    if len(normalized) < 30:
        raise ResumeParseError("The PDF appears scanned or contains no extractable text")
    return normalized[:30000]


def _clean_resume_line(line: str) -> tuple[str, bool]:
    line = re.sub(r"\s+", " ", line).strip()
    is_bullet = bool(re.match(r"^(?:[-*•▪◦‣]|\d+[.)])\s+", line))
    line = re.sub(r"^(?:[-*•▪◦‣]|\d+[.)])\s+", "", line).strip()
    return line, is_bullet


def _section_heading_match(
    line: str,
    headings: tuple[str, ...],
) -> tuple[bool, str | None]:
    cleaned, _ = _clean_resume_line(line)
    alternatives = "|".join(
        re.escape(heading)
        for heading in sorted(headings, key=len, reverse=True)
    )
    match = re.fullmatch(
        rf"(?:{alternatives})(?:\s*[:|–—-]\s*(.*))?",
        cleaned,
        re.I,
    )
    if not match:
        return False, None
    return True, (match.group(1) or "").strip() or None


def split_section(text: str, headings: tuple[str, ...]) -> list[str]:
    section_lines: list[str] = []
    in_section = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        is_target_heading, heading_content = _section_heading_match(line, headings)
        if is_target_heading:
            in_section = True
            if heading_content:
                section_lines.append(heading_content)
            continue
        if in_section:
            is_other_heading, _ = _section_heading_match(line, SECTION_HEADINGS)
            if is_other_heading:
                break
            section_lines.append(line)
    return section_lines


def _split_list(value: str) -> list[str]:
    return [part.strip(" \t,;|") for part in re.split(r"[,;|]", value) if part.strip(" \t,;|")]


def _is_project_title(line: str, is_bullet: bool) -> bool:
    if len(line) > 110 or len(line.split()) > 13 or re.search(r"[.!?]$", line):
        return False
    if re.match(
        r"^(?:built|created|developed|designed|implemented|used|worked|"
        r"led|managed|improved|integrated|deployed|conducted|responsible|"
        r"a|an|the|this|using|leveraging|leveraged)\b",
        line,
        re.I,
    ):
        return False
    return (
        not is_bullet
        or bool(re.match(r"^project(?:\s+\d+)?\b", line, re.I))
        or len(line.split()) <= 7
    )


def _parse_project_header(line: str) -> tuple[str, str | None, list[str]]:
    project_label = re.match(r"^project(?:\s+\d+)?\s*:\s*(.+)$", line, re.I)
    if project_label:
        line = project_label.group(1).strip()

    tech_match = EXPLICIT_TECH_PATTERN.match(line)
    if tech_match:
        return "", None, _split_list(tech_match.group(1))

    title = line
    description = None
    separator = re.search(r"\s+[|]\s+|\s+[—–]\s+|\s+-\s+", line)
    if separator:
        title = line[:separator.start()].strip()
        details = line[separator.end():].strip()
        explicit_tech = EXPLICIT_TECH_PATTERN.match(details)
        if explicit_tech:
            technologies = _split_list(explicit_tech.group(1))
            return title, None, technologies
        if details:
            description = details

    return title.strip(" :-|"), description, []


def _extract_projects(lines: list[str]) -> list[ProjectItem]:
    projects: list[ProjectItem] = []
    current: dict[str, object] | None = None

    def save_current() -> None:
        if current and current.get("name"):
            projects.append(ProjectItem(
                name=str(current["name"])[:255],
                description=" ".join(current["description"]).strip()[:2000] or None,
                technologies=list(dict.fromkeys(current["technologies"])),
            ))

    for raw_line in lines:
        line, is_bullet = _clean_resume_line(raw_line)
        if not line:
            continue
        tech_match = EXPLICIT_TECH_PATTERN.match(line)
        if tech_match:
            if current:
                current["technologies"].extend(_split_list(tech_match.group(1)))
            continue

        title, inline_description, inline_technologies = _parse_project_header(line)
        starts_project = bool(title) and _is_project_title(title, is_bullet)
        if starts_project and (current is None or current.get("name")):
            save_current()
            current = {
                "name": title,
                "description": [inline_description] if inline_description else [],
                "technologies": inline_technologies,
            }
        elif current:
            if inline_technologies:
                current["technologies"].extend(inline_technologies)
            if inline_description:
                current["description"].append(inline_description)
            elif title:
                current["description"].append(title)

    save_current()
    return projects


def _extract_duration(line: str) -> tuple[str, str | None]:
    match = DATE_RANGE_PATTERN.search(line)
    if not match:
        return line.strip(), None
    return (line[:match.start()] + line[match.end():]).strip(" ,|—–-"), match.group(0)


def _parse_experience_header(line: str) -> dict[str, str | None]:
    header, duration = _extract_duration(line)
    parts = [part.strip(" ,|—–-") for part in re.split(r"\s*[|]\s*", header) if part.strip(" ,|—–-")]
    title = None
    organization = None

    if len(parts) >= 2:
        title, organization = parts[0], parts[1]
    elif parts:
        at_match = re.match(r"(.+?)\s+(?:at|@)\s+(.+)", parts[0], re.I)
        if at_match:
            title, organization = at_match.group(1).strip(), at_match.group(2).strip()
        else:
            role_and_organization = re.split(
                r"\s+(?:[—–]|-)\s+",
                parts[0],
                maxsplit=1,
            )
            title = role_and_organization[0].strip()
            if len(role_and_organization) == 2:
                organization = role_and_organization[1].strip()

    return {
        "title": title or None,
        "organization": organization or None,
        "duration": duration,
    }


def _looks_like_experience_header(line: str) -> bool:
    return bool(
        DATE_RANGE_PATTERN.search(line)
        or re.search(r"\s+(?:at|@)\s+", line, re.I)
        or re.search(r"\s+[|]\s+", line)
        or (
            re.search(r"\s+(?:[—–]|-)\s+", line)
            and any(term in line.lower() for term in EXPERIENCE_ROLE_TERMS)
        )
        or re.match(r"^(?:role|title|position|company|organization|employer|duration)\s*:", line, re.I)
    )


def _looks_like_role_title(line: str) -> bool:
    lower = line.lower()
    return (
        len(line) <= 100
        and len(line.split()) <= 8
        and not re.search(r"[.!?]$", line)
        and not re.match(
            r"^(?:worked|collaborated|responsible|managed|built|developed|"
            r"led|improved|created|implemented)\b",
            lower,
        )
        and any(term in lower for term in EXPERIENCE_ROLE_TERMS)
    )


def _extract_experience(lines: list[str]) -> list[ExperienceItem]:
    entries: list[ExperienceItem] = []
    current: dict[str, object] | None = None

    def save_current() -> None:
        if current:
            entries.append(ExperienceItem(
                title=current.get("title"),
                organization=current.get("organization"),
                duration=current.get("duration"),
                description=" ".join(current["description"]).strip()[:2000] or None,
            ))

    for raw_line in lines:
        line, is_bullet = _clean_resume_line(raw_line)
        if not line:
            continue

        explicit_field = re.match(
            r"^(role|title|position|company|organization|employer|duration)\s*:\s*(.+)$",
            line,
            re.I,
        )
        if explicit_field:
            key = explicit_field.group(1).lower()
            value = explicit_field.group(2).strip()
            if current is None:
                current = {"title": None, "organization": None, "duration": None, "description": []}
            target = "organization" if key in {"company", "organization", "employer"} else (
                "duration" if key == "duration" else "title"
            )
            current[target] = value
            continue

        if _looks_like_experience_header(line):
            if current and (current["description"] or current.get("duration")):
                save_current()
                current = None
            if current and current.get("title") and not current.get("organization") and not current.get("duration"):
                line = f"{current['title']} | {line}"
                current = None
            parsed = _parse_experience_header(line)
            if current:
                for key, value in parsed.items():
                    if value and not current.get(key):
                        current[key] = value
            else:
                current = {**parsed, "description": []}
            continue

        if current is None:
            current = {"title": None, "organization": None, "duration": None, "description": []}
        elif (
            not is_bullet
            and current.get("title")
            and not current.get("organization")
            and not current.get("duration")
            and not current["description"]
            and len(line) <= 120
            and not re.search(r"[.!?]$", line)
        ):
            current["organization"] = line
            continue
        elif current["description"] and not is_bullet and _looks_like_role_title(line):
            save_current()
            current = {**_parse_experience_header(line), "description": []}
            continue

        current["description"].append(line)

    save_current()
    return entries


def _split_certifications(line: str) -> list[str]:
    certifications: list[str] = []
    for group in re.split(r"\s*[;|]\s*", line):
        comma_parts = [part.strip(" ,") for part in group.split(",") if part.strip(" ,")]
        if len(comma_parts) > 1 and all(
            CERTIFICATION_MARKER_PATTERN.search(part) for part in comma_parts
        ):
            certifications.extend(comma_parts)
        elif group.strip(" ,"):
            certifications.append(group.strip(" ,"))
    return certifications


def extract_structured_profile(text: str) -> ResumeProfileExtract:
    email_match = re.search(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    email = email_match.group(0).lower() if email_match else None

    first_lines = [line.strip() for line in text.splitlines() if line.strip()][:8]
    name = None
    for line in first_lines:
        if "@" not in line and not re.search(r"\b(phone|email|linkedin|github)\b", line, re.I):
            words = line.split()
            if 2 <= len(words) <= 5 and all(word.replace(".", "").isalpha() for word in words):
                name = line[:255]
                break

    lower = text.lower()
    skills = sorted({token for token in SKILL_TOKENS if re.search(rf"\b{re.escape(token)}\b", lower)})

    education_lines = split_section(text, ("education", "academic"))
    university = None
    education = None
    if education_lines:
        education = " ".join(education_lines[:3])[:2000]
        university_match = re.search(
            r"\b(?:[A-Z][A-Za-z0-9&.,' -]{3,}(?:University|Institute|College|School|Academy))\b",
            education,
            re.I,
        )
        university = university_match.group(0).strip()[:255] if university_match else None

    projects = _extract_projects(
        split_section(text, ("projects", "selected projects", "project experience"))
    )[:10]

    certifications: list[str] = []
    certification_lines = split_section(text, ("certifications", "licenses"))
    for line in certification_lines:
        cleaned, _ = _clean_resume_line(line)
        for certification in _split_certifications(cleaned):
            if len(certification) > 3 and certification.casefold() not in {
                item.casefold() for item in certifications
            }:
                certifications.append(certification[:255])
            if len(certifications) == 10:
                break
        if len(certifications) == 10:
            break

    experience = _extract_experience(
        split_section(
            text,
            ("experience", "professional experience", "work experience", "employment"),
        )
    )[:12]

    return ResumeProfileExtract(
        full_name=name,
        email=email,
        education=education,
        university=university,
        skills=skills,
        projects=projects,
        experience=experience,
        certifications=certifications,
    )


async def validate_and_store_resume(upload: UploadFile, auth_user_id: UUID) -> tuple[dict, str, str]:
    if not upload.filename:
        raise HTTPException(status_code=400, detail="Resume filename is required")
    if upload.filename.lower().endswith(".pdf") is False:
        raise HTTPException(status_code=400, detail="Only PDF resume files are supported")
    content_type = (upload.content_type or "").lower()
    if content_type not in {"application/pdf", "application/x-pdf"}:
        raise HTTPException(status_code=400, detail="Invalid resume MIME type")
    settings = get_settings()
    user_dir = get_safe_user_resume_dir(auth_user_id)
    temp_path: Path | None = None
    content = bytearray()
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            prefix=".resume-",
            suffix=".pdf",
            dir=user_dir,
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            while True:
                chunk = await upload.read(64 * 1024)
                if not chunk:
                    break
                if len(content) + len(chunk) > settings.resume_max_bytes:
                    raise HTTPException(status_code=413, detail="Resume exceeds the maximum allowed size")
                content.extend(chunk)
                temp_file.write(chunk)
        if not content:
            raise HTTPException(status_code=400, detail="Resume file is empty")
        text = extract_pdf_text(content)
    except ResumeParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except HTTPException:
        if temp_path:
            temp_path.unlink(missing_ok=True)
        raise
    except (OSError, ValueError) as exc:
        if temp_path:
            temp_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Resume could not be stored") from exc
    extracted = extract_structured_profile(text)
    stored_name = f"{uuid4()}.pdf"
    storage_path = user_dir / stored_name
    try:
        os.replace(temp_path, storage_path)
    except OSError as exc:
        if temp_path:
            temp_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Resume could not be stored") from exc
    return {
        "extracted": extracted,
        "resume_text_preview": text[:5000],
        "resume_filename": upload.filename,
        "resume_size_bytes": len(content),
        "resume_storage_path": str(storage_path),
        "resume_text": text,
    }, str(storage_path), content_type
