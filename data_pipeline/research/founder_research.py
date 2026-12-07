"""Founder research orchestration."""

from ..extraction.founder_extractor import extract_founders


def research_founders(startups: list):
    return extract_founders(startups)
