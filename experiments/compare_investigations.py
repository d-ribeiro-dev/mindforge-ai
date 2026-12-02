"""Compare investigation modes using the same failure context."""

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from mindforge.core import run_investigation
from mindforge.memory import MEMORY_PATH


RESEARCH_ROOT = Path(r"F:\mindforge-research")
EVIDENCE_DIR = RESEARCH_ROOT / "evidence" / "comparisons"

MODES = ("baseline", "lexical", "semantic")
TOP_K = 3


def load_case(case_id: str) -> dict:
    """Load the investigation context without historical solutions."""

    if case_id != "MF-002":
        raise ValueError(f"Unsupported case: {case_id}")

    source_path = (
        RESEARCH_ROOT
        / "black-fixed"
        / "src"
        / "black"
        / "comments.py"
    )

    source = source_path.read_text(encoding="utf-8")

    start = source.index(
        "def _find_compound_statement_context("
    )
    end = source.index(
        "def is_fmt_on(",
        start,
    )

    original_input = (
        'with open("file.txt") as f:    '
        'content = f.read() # fmt: skip\n'
    )

    first_pass_output = (
        'with\nopen("file.txt") as f:    '
        'content = f.read() # fmt: skip\n'
    )

    description = (
        "Black fails to format a valid one-line with statement "
        "protected by a fmt: skip directive.\n"
        "Configuration: black.Mode(preview=True).\n"
        f"Original input: {original_input!r}\n"
        f"Observed first-pass output: {first_pass_output!r}\n"
        "Expected behavior: preserve the protected source exactly.\n"
        "The first formatting pass completes, but the second "
        "pass raises InvalidInput."
    )

    error_message = (
        "black/__init__.py:1221 in format_str\n"
        "black/__init__.py:1233 in _format_str_once\n"
        "black/parsing.py:98 in lib2to3_parse\n"
        "black.parsing.InvalidInput: Cannot parse: 1:4: with"
    )

    return {
        "case_id": case_id,
        "base_commit": (
            "300d1d8f82a463f5e67971df5950f7643b22b8a3"
        ),
        "description": description,
        "source_code": source[start:end],
        "error_message": error_message,
    }


def memory_hash() -> str:
    """Identify the memory version used by the experiment."""

    return hashlib.sha256(
        MEMORY_PATH.read_bytes()
    ).hexdigest()


def run_comparison(case_id: str) -> Path:
    """Run all investigation modes and preserve their results."""

    context = load_case(case_id)
    initial_memory_hash = memory_hash()

    timestamp = datetime.now(timezone.utc).isoformat()

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    evidence_path = EVIDENCE_DIR / (
        f"{case_id}_{timestamp.replace(':', '-')}.json"
    )

    report = {
        "case_id": case_id,
        "experiment_type": "knowledge_transfer_comparison",
        "timestamp": timestamp,
        "context": context,
        "memory_sha256": initial_memory_hash,
        "top_k": TOP_K,
        "allow_fallback": False,
        "status": "running",
        "results": {},
    }

    def save_report() -> None:
        evidence_path.write_text(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    save_report()

    for mode in MODES:
        if memory_hash() != initial_memory_hash:
            report["status"] = "invalid_memory_changed"
            save_report()
            raise RuntimeError(
                "Knowledge memory changed during comparison."
            )

        print(f"\nRunning mode: {mode}", flush=True)

        started = time.perf_counter()

        try:
            result = run_investigation(
                description=context["description"],
                source_code=context["source_code"],
                error_message=context["error_message"],
                mode=mode,
                top_k=TOP_K,
                allow_fallback=False,
            )

            report["results"][mode] = {
                "status": "completed",
                "duration_seconds": round(
                    time.perf_counter() - started, 3
                ),
                "result": result,
            }

            print(f"Completed: {mode}")

        except Exception as error:
            report["results"][mode] = {
                "status": "failed",
                "duration_seconds": round(
                    time.perf_counter() - started, 3
                ),
                "error_type": type(error).__name__,
            }

            print(
                f"Failed: {mode} "
                f"({type(error).__name__})"
            )

        save_report()

    if memory_hash() != initial_memory_hash:
        report["status"] = "invalid_memory_changed"
    elif all(
        report["results"][mode]["status"] == "completed"
        for mode in MODES
    ):
        report["status"] = "pending_validation"
    else:
        report["status"] = "incomplete"

    save_report()

    return evidence_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare MindForge investigation modes."
    )

    parser.add_argument(
        "--case",
        required=True,
        choices=["MF-002"],
    )

    args = parser.parse_args()

    evidence_path = run_comparison(args.case)

    print(f"\nEvidence saved: {evidence_path}")


if __name__ == "__main__":
    main()