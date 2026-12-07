"""Official website discovery helpers."""

from ..processing.data_cleaner import normalize_domain, normalize_website


def discover_official_site(value: str) -> tuple[str, str]:
    website = normalize_website(value)
    return website, normalize_domain(value)
