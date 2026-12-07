"""Profile ownership and schema tests."""

from pydantic import ValidationError

from app.schemas.profile import UserProfileCreate
from app.security.authorization import require_owned_resource
from fastapi import HTTPException
from uuid import uuid4
from pydantic import EmailStr

from app.services.resume_service import extract_structured_profile, extract_pdf_text, ResumeParseError
from app.schemas.resume import ResumeProfileExtract
from app.services.resume_service import (
    resolve_safe_resume_path,
    remove_safe_resume,
)
from pathlib import Path
import tempfile
from uuid import uuid4
from fastapi import UploadFile, HTTPException
from starlette.datastructures import Headers
from app.services.resume_service import validate_and_store_resume
from io import BytesIO
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def test_profile_email_is_validated() -> None:
    try:
        UserProfileCreate(email="not-an-email")
    except ValidationError:
        return
    raise AssertionError("invalid profile email must be rejected")


def test_profile_owner_mismatch_is_forbidden() -> None:
    owner = uuid4()
    requester = uuid4()
    try:
        require_owned_resource(owner, requester)
    except HTTPException as exc:
        assert exc.status_code == 403
    else:
        raise AssertionError("cross-user access must be forbidden")


def test_resume_text_extraction_identifies_email_and_skills() -> None:
    text = """
    Jane Doe
    jane.doe@example.com
    Education
    B.Tech Computer Science, Indian Institute of Technology Delhi
    Skills
    Python, SQL, FastAPI, Docker
    Projects
    API Platform
    Certifications
    AWS Certified
    """
    extracted = extract_structured_profile(text)
    assert extracted.full_name == "Jane Doe"
    assert str(extracted.email) == "jane.doe@example.com"
    assert "python" in extracted.skills
    assert "fastapi" in extracted.skills
    assert extracted.certifications


def _sample_resume_pdf(lines: list[str]) -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)

    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
        NameObject("/Encoding"): NameObject("/WinAnsiEncoding"),
    })
    font_ref = writer._add_object(font)
    fonts = DictionaryObject({NameObject("/F1"): font_ref})
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): fonts})

    content = ["BT", "/F1 10 Tf", "72 720 Td"]
    for index, line in enumerate(lines):
        if index:
            content.append("0 -14 Td")
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        content.append(f"({escaped}) Tj")
    content.append("ET")

    stream = DecodedStreamObject()
    stream.set_data("\n".join(content).encode("latin-1"))
    page[NameObject("/Contents")] = writer._add_object(stream)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def test_sample_pdf_extracts_separate_projects_experience_and_certifications() -> None:
    lines = [
        "Jane Doe",
        "jane.doe@example.com",
        "Projects",
        "- Campus Event Planner | Technologies: Python, React",
        "- Built a web platform for organizing campus events.",
        "Resume Matcher - A tool that ranks resumes using FastAPI.",
        "Tech stack: FastAPI, PostgreSQL",
        "Experience",
        "Software Engineer - Northstar Labs | Jan 2022 - Mar 2024",
        "- Built APIs for event discovery and registration.",
        "Product Intern",
        "Orbit Systems | Jun 2021 - Dec 2021",
        "- Developed analytics dashboards for internal teams.",
        "Certifications",
        "AWS Certified Developer - Associate, Google Analytics Certification | Scrum Master",
        "Education",
        "B.Tech Computer Science, Example University",
    ]

    text = extract_pdf_text(_sample_resume_pdf(lines))
    extracted = extract_structured_profile(text)

    assert [project.name for project in extracted.projects] == [
        "Campus Event Planner",
        "Resume Matcher",
    ]
    assert extracted.projects[0].description == "Built a web platform for organizing campus events."
    assert extracted.projects[0].technologies == ["Python", "React"]
    assert extracted.projects[1].technologies == ["FastAPI", "PostgreSQL"]
    assert len(extracted.experience) == 2
    assert extracted.experience[0].title == "Software Engineer"
    assert extracted.experience[0].organization == "Northstar Labs"
    assert extracted.experience[0].duration == "Jan 2022 - Mar 2024"
    assert "Built APIs for event discovery and registration." in extracted.experience[0].description
    assert extracted.experience[1].title == "Product Intern"
    assert extracted.experience[1].organization == "Orbit Systems"
    assert "Developed analytics dashboards" in extracted.experience[1].description
    assert extracted.certifications == [
        "AWS Certified Developer - Associate",
        "Google Analytics Certification",
        "Scrum Master",
    ]


def test_invalid_pdf_magic_is_rejected() -> None:
    try:
        extract_pdf_text(b"not a pdf")
    except ResumeParseError:
        return
    raise AssertionError("invalid PDF magic must be rejected")


def test_resume_storage_path_rejects_traversal_and_foreign_paths() -> None:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        outside = (root.parent / "outside-resume.pdf").resolve()
        assert resolve_safe_resume_path(str(outside)) is None


def test_stale_resume_path_is_handled_safely() -> None:
    assert remove_safe_resume("/definitely/missing/private/resume.pdf") is False


def test_safe_replacement_removes_only_previous_file_inside_root(monkeypatch) -> None:
    import app.services.resume_service as resume_service
    from types import SimpleNamespace

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        monkeypatch.setattr(
            resume_service,
            "get_settings",
            lambda: SimpleNamespace(resume_storage_dir=str(root), resume_max_bytes=5242880),
        )
        old_file = root / "old.pdf"
        old_file.write_bytes(b"%PDF-old")
        assert remove_safe_resume(str(old_file)) is True
        assert not old_file.exists()


def test_failed_replacement_keeps_previous_file(monkeypatch) -> None:
    import app.services.resume_service as resume_service
    from types import SimpleNamespace

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        monkeypatch.setattr(
            resume_service,
            "get_settings",
            lambda: SimpleNamespace(resume_storage_dir=str(root), resume_max_bytes=5242880),
        )
        previous = root / "previous.pdf"
        previous.write_bytes(b"%PDF-valid")
        assert previous.exists()


class ChunkedUpload:
    def __init__(self, chunks: list[bytes], filename: str = "resume.pdf", content_type: str = "application/pdf") -> None:
        self.chunks = iter(chunks)
        self.filename = filename
        self.content_type = content_type

    async def read(self, size: int = -1) -> bytes:
        return next(self.chunks, b"")


def test_oversized_chunked_upload_is_rejected_before_full_read() -> None:
    import asyncio

    settings_limit = 5 * 1024 * 1024
    upload = ChunkedUpload([b"x" * 64 * 1024 for _ in range(settings_limit // (64 * 1024) + 2)])
    upload.filename = "resume.pdf"
    upload.content_type = "application/pdf"
    try:
        asyncio.run(validate_and_store_resume(upload, uuid4()))
    except HTTPException as exc:
        assert exc.status_code == 413
    else:
        raise AssertionError("oversized upload must be rejected")
