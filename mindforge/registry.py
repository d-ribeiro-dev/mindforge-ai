"""Controlled registration of validated engineering knowledge."""

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from mindforge.memory import MEMORY_PATH, load_knowledge


def _validate_registration(validation: dict) -> None:
    """Require reviewed and validated execution evidence."""

    if not isinstance(validation, dict):
        raise ValueError("Invalid validation.")

    if validation.get("status") != "validated":
        raise ValueError("Knowledge requires validated evidence.")

    if validation.get("human_approved") is not True:
        raise ValueError("Human approval is required.")

    if validation.get("results") != {
        "before": "failed",
        "after": "passed",
        "regression": "passed",
    }:
        raise ValueError("Invalid validation results.")

    references = validation.get("evidence_references")

    if not isinstance(references, list) or not references:
        raise ValueError("Execution evidence is required.")

    if any(
        not isinstance(ref, str) or not ref.strip()
        for ref in references
    ):
        raise ValueError("Invalid evidence reference.")


def _save_knowledge(updated_records: list, path: Path) -> None:
    """Save knowledge atomically after validating its structure."""

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)

            json.dump(
                updated_records,
                temporary_file,
                indent=2,
                ensure_ascii=False,
            )

            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        load_knowledge(temporary_path)
        os.replace(temporary_path, path)

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def register_knowledge(
    record: dict,
    validation: dict,
    path: Path = MEMORY_PATH,
) -> dict:
    """Register reviewed knowledge without overwriting existing records."""

    _validate_registration(validation)

    if not isinstance(record, dict):
        raise ValueError("Invalid knowledge record.")

    record_id = record.get("id")

    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("Invalid record ID.")

    required_fields = {
        "context": dict,
        "symptoms": list,
        "root_cause": str,
        "solution": str,
        "failure_pattern": str,
        "applicability": list,
        "regression_tests": list,
        "lessons": list,
        "known_limitations": list,
        "related_cases": list,
        "tags": list,
        "provenance": dict,
        "created_at": str,
    }

    for field, expected_type in required_fields.items():
        if not isinstance(record.get(field), expected_type):
            raise ValueError(f"Invalid knowledge field: {field}")

    path = Path(path)
    records = load_knowledge(path)

    if any(item["id"] == record_id for item in records):
        raise ValueError(f"Duplicate record: {record_id}")

    approved_record = {
        **record,
        "status": "approved",
        "evidence_level": "runtime_verified",
        "validation": validation,
        "reuse_history": [],
        "revision_history": [],
    }

    updated_records = [*records, approved_record]

    _save_knowledge(updated_records, path)

    return {
        "status": "registered",
        "record_id": record_id,
        "total_records": len(updated_records),
    }


def record_reuse(
    record_id: str,
    case_id: str,
    validation: dict,
    path: Path = MEMORY_PATH,
) -> dict:
    """Record validated reuse without duplicating existing knowledge."""

    _validate_registration(validation)

    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError("Invalid record ID.")

    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("Invalid case ID.")

    path = Path(path)
    records = load_knowledge(path)

    for record in records:
        if record["id"] != record_id:
            continue

        history = record.get("reuse_history", [])

        if not isinstance(history, list):
            raise ValueError("Invalid reuse history.")

        if any(not isinstance(entry, dict) for entry in history):
            raise ValueError("Invalid reuse history entry.")

        if any(
            entry.get("case_id") == case_id
            and entry.get("validation") == validation
            for entry in history
        ):
            raise ValueError("Duplicate reuse evidence.")

        reuse_entry = {
            "case_id": case_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "validation": validation,
        }

        record["reuse_history"] = [*history, reuse_entry]

        _save_knowledge(records, path)

        return {
            "status": "reuse_recorded",
            "record_id": record_id,
            "case_id": case_id,
            "total_reuses": len(record["reuse_history"]),
            "total_records": len(records),
        }

    raise ValueError(f"Knowledge record not found: {record_id}")