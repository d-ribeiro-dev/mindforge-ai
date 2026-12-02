"""Request a revision after a proposed regression test fails validation."""

import json
from datetime import datetime, timezone
from pathlib import Path

from mindforge.core import run_investigation


RESEARCH_ROOT = Path(r"F:\mindforge-research")

ORIGINAL_REPORT = (
    RESEARCH_ROOT
    / "evidence"
    / "investigations"
    / "MF-001_2026-12-02T15-36-48.778039+00-00.json"
)


def main():
    original = json.loads(
        ORIGINAL_REPORT.read_text(encoding="utf-8")
    )

    original_input = original["input"]

    previous_report = original["result"]["investigation"]["report"]

    feedback = {
        "before": {
            "status": "failed",
            "error": "AssertionError at assert result == src",
        },
        "after": {
            "status": "failed",
            "error": "AssertionError at assert result == src",
        },
        "validation_status": "rejected",
        "reason": (
            "The proposed regression test fails in both "
            "the buggy and corrected versions. "
            "It does not distinguish the original defect."
        ),
        "evidence_origin": "human-reviewed terminal output",
    }

    description = (
        original_input["description"]
        + "\n\nPrevious investigation:\n"
        + json.dumps(previous_report, ensure_ascii=False)
        + "\n\nObserved validation feedback:\n"
        + json.dumps(feedback, ensure_ascii=False)
        + "\n\nRevise the proposed regression test. "
        "Investigate why it fails in both versions. "
        "Propose one minimal revised test that reproduces "
        "the original defect and passes after correction. "
        "Do not claim successful execution without evidence."
    )

    print("Revising MF-001 investigation...")

    result = run_investigation(
        description=description,
        source_code=original_input["source_code"],
        error_message=original_input["error_message"],
        mode="semantic",
        top_k=3,
        allow_fallback=False,
    )

    timestamp = datetime.now(timezone.utc).isoformat()

    report = {
        "case_id": "MF-001",
        "experiment_type": "investigation_revision",
        "revision": 1,
        "known_case": True,
        "timestamp": timestamp,
        "original_report": ORIGINAL_REPORT.name,
        "validation_feedback": feedback,
        "result": result,
    }

    evidence_dir = RESEARCH_ROOT / "evidence" / "revisions"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    filename = timestamp.replace(":", "-")

    evidence_path = (
        evidence_dir / f"MF-001_revision_1_{filename}.json"
    )

    with evidence_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("\nREVISION REPORT")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\nEvidence saved: {evidence_path}")


if __name__ == "__main__":
    main()