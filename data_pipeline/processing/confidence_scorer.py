def startup_confidence(official_website: bool, credible_source: bool, evidence_count: int) -> float:
    score = 20.0 if official_website else 0.0
    score += 35.0 if credible_source else 0.0
    score += min(evidence_count * 10.0, 30.0)
    return min(score + 15.0, 100.0)


def founder_confidence(official_evidence: bool, independent_evidence: bool, role_clear: bool) -> float:
    score = 40.0 if official_evidence else 0.0
    score += 25.0 if independent_evidence else 0.0
    score += 25.0 if role_clear else 0.0
    return min(score + 10.0, 100.0)


def email_confidence(direct_public_evidence: bool, source_reliable: bool, association_clear: bool, provider_verified: bool = False) -> float:
    score = 40.0 if direct_public_evidence else 0.0
    score += 30.0 if source_reliable else 0.0
    score += 20.0 if association_clear else 0.0
    score += 10.0 if provider_verified else 0.0
    return min(score, 100.0)


def evidence_confidences(
    *,
    identity_source: bool,
    operating_source: bool,
    stage_source: bool,
    founder_source: bool,
    contact_source: bool,
) -> dict[str, float]:
    """Return independent evidence-dimension scores."""
    return {
        "company_identity_confidence": 90.0 if identity_source else 20.0,
        "operating_status_confidence": 90.0 if operating_source else 10.0,
        "startup_stage_confidence": 85.0 if stage_source else 10.0,
        "founder_identity_confidence": 90.0 if founder_source else 0.0,
        "contact_evidence_confidence": 90.0 if contact_source else 0.0,
    }
