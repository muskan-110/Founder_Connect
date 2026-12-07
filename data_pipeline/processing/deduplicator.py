from re import sub


def normalize_name(value: str) -> str:
    return sub(r"[^a-z0-9 ]+", "", value.lower()).strip()


def deduplicate_startups(records: list) -> tuple[list, list]:
    unique = {}
    duplicates = []
    for record in records:
        key = getattr(record, "domain", "").lower()
        if not key:
            key = normalize_name(record.name)
        if key in unique:
            duplicates.append(record)
        else:
            unique[key] = record
    return list(unique.values()), duplicates


def deduplicate_founders(records: list) -> tuple[list, list]:
    unique = {}
    duplicates = []
    for record in records:
        key = (normalize_name(record.full_name), normalize_name(record.startup_name))
        if key in unique:
            duplicates.append(record)
        else:
            unique[key] = record
    return list(unique.values()), duplicates
