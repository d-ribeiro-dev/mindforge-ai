"""Investigate a real historical Black failure."""

import json
from datetime import datetime, timezone
from pathlib import Path

from mindforge.core import run_investigation


RESEARCH_ROOT = Path(r"F:\mindforge-research")

SOURCE_FILE = (
    RESEARCH_ROOT
    / "black-buggy"
    / "src"
    / "black"
    / "linegen.py"
)

CASE_ID = "MF-001"


def load_source():
    """Extract the relevant function from the buggy version."""

    source = SOURCE_FILE.read_text(encoding="utf-8")

    start = source.index("    def visit_tname(")
    end = source.index("    def visit_STRING(", start)

    return source[start:end].strip("\n")


def main():
    source_code = load_source()

    description = (
        "Black fails when formatting a function with an "
        "annotated parameter and a fmt: skip directive. "
        "The protected source must remain unchanged. "
        "Reproduction input: "
        "def f(x: int): return x # fmt: skip"
    )

    error_message = (
        "AssertionError in src/black/linegen.py, "
        "function visit_tname, line 465."
    )

    print(f"Investigating {CASE_ID}...")
    print("Retrieval mode: semantic")

    result = run_investigation(
        description=description,
        source_code=source_code,
        error_message=error_message,
        mode="semantic",
        top_k=3,
        allow_fallback=False,
    )

    report = {
        "case_id": CASE_ID,
        "experiment_type": "integration",
        "known_case": True,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "input": {
            "description": description,
            "source_code": source_code,
            "error_message": error_message,
        },
        "result": result,
    }

    evidence_dir = (
        RESEARCH_ROOT / "evidence" / "investigations"
    )

    evidence_dir.mkdir(parents=True, exist_ok=True)

    timestamp = report["timestamp"].replace(":", "-")

    evidence_path = (
        evidence_dir / f"{CASE_ID}_{timestamp}.json"
    )

    with evidence_path.open("x", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print("\nINVESTIGATION REPORT")
    print(json.dumps(report, indent=2, ensure_ascii=False))

    print(f"\nEvidence saved: {evidence_path}")


if __name__ == "__main__":
    main()