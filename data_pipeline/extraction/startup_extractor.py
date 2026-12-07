"""Deterministic startup field extraction helpers."""

from ..processing.data_cleaner import normalize_domain, normalize_website


def extract_site_identity(name: str, website: str, description: str | None = None) -> dict:
    return {
        "name": name,
        "website": normalize_website(website),
        "domain": normalize_domain(website),
        "description": description,
    }
