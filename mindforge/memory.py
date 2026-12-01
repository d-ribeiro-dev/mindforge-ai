"""Engineering knowledge storage and retrieval."""

import json
from pathlib import Path

MEMORY_PATH = (
    Path(__file__).resolve().parent.parent
    / "memory"
    / "knowledge.json"
)

ALLOWED_EVIDENCE = {
    "source_verified",
    "runtime_verified",
}


def load_knowledge(path: Path = MEMORY_PATH) -> list[dict]:
    """Load approved engineering knowledge."""

    with path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("Knowledge must be a list of records.")

    seen_ids = set()

    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Invalid knowledge record.")

        record_id = record.get("id")

        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError("Invalid record ID.")

        if record_id in seen_ids:
            raise ValueError(f"Duplicate record: {record_id}")

        if record.get("evidence_level") not in ALLOWED_EVIDENCE:
            raise ValueError(f"Invalid evidence: {record_id}")

        if record.get("status") != "approved":
            raise ValueError(f"Unapproved record: {record_id}")

        seen_ids.add(record_id)

    return records