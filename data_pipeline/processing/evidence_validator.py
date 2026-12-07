"""Evidence quality validation for startup research records."""


def validate_operating_status(status: str | None, evidence_source_count: int) -> str:
    if status == "confirmed_operating" and evidence_source_count < 1:
        return "needs_review"
    if status not in {"confirmed_operating", "not_operating", "needs_review"}:
        return "needs_review"
    return status or "needs_review"


def validate_stage(stage: str | None, stage_source_count: int) -> str:
    allowed = {"pre_seed", "seed", "series_a", "series_b", "scale_up", "mature", "needs_review"}
    if stage not in allowed:
        return "needs_review"
    if stage != "needs_review" and stage_source_count < 1:
        return "needs_review"
    return stage


def validate_confidence(value: float | None) -> float:
    if value is None:
        return 0.0
    return max(0.0, min(100.0, float(value)))
