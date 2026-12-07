"""Extract only emails explicitly present in supplied HTML/text."""

import re


EMAIL_PATTERN = re.compile(r"(?<![A-Z0-9._%+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)


def extract_emails(text: str) -> list[str]:
    return sorted(set(match.lower() for match in EMAIL_PATTERN.findall(text)))
