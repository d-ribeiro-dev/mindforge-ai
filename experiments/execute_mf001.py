import json
from pathlib import Path

from mindforge.executor import ApprovedOperation, ControlledExecutor
from mindforge.validator import validate_evidence

RESEARCH_ROOT = Path(r"F:\mindforge-research")
PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEST_SCRIPT = PROJECT_ROOT / "experiments" / "verify_mf001.py"


def classify_result(result):
    if result["status"] != "completed":
        return "not_run"

    exit_code = result["exit_code"]
    stdout = result["stdout"]

    if result["operation_id"] == "regression":
        if exit_code == 0 and "1 passed" in stdout:
            return "passed"

        if exit_code == 1 and "1 failed" in stdout:
            return "failed"

        return "not_run"

    if exit_code == 0 and "PASS: Protected source preserved." in stdout:
        return "passed"

    if exit_code == 1 and (
        "FAIL: Black raised AssertionError." in stdout
        or "FAIL: Protected source was modified." in stdout
    ):
        return "failed"

    return "not_run"


def main():
    operations = {}

    for name, directory in (
        ("before", "black-buggy"),
        ("after", "black-fixed"),
    ):
        environment = RESEARCH_ROOT / directory

        operations[name] = ApprovedOperation(
            command=(
                str(environment / ".venv" / "Scripts" / "python.exe"),
                str(TEST_SCRIPT),
            ),
            working_directory=environment,
            timeout_seconds=30,
        )

    fixed = RESEARCH_ROOT / "black-fixed"

    operations["regression"] = ApprovedOperation(
        command=(
            str(fixed / ".venv" / "Scripts" / "python.exe"),
            "-m",
            "pytest",
            str(fixed / "tests" / "test_format.py"),
            "-k",
            "fmtskip10",
            "-v",
        ),
        working_directory=fixed,
        timeout_seconds=30,
    )

    executor = ControlledExecutor(
        allowed_root=RESEARCH_ROOT,
        operations=operations,
    )

    results = {}
    evidence_references = []

    for operation_id in ("before", "after", "regression"):
        result = executor.execute(
            operation_id,
            human_approved=True,
        )

        print(json.dumps(result, indent=2))

        classification = classify_result(result)
        results[operation_id] = classification

        if classification != "not_run":
            evidence_references.append(f"MF-001:{operation_id}:{result['timestamp']}")

    reviewable = (
        results["before"] == "failed"
        and results["after"] == "passed"
        and results["regression"] == "passed"
    )

    human_approved = False

    if reviewable:
        print("\nAll expected test results were obtained.")
        human_approved = (
            input("Approve reviewed evidence? [y/N]: ").strip().lower() == "y"
        )

    validation = validate_evidence(
        before=results["before"],
        after=results["after"],
        regression=results["regression"],
        evidence_references=evidence_references,
        human_approved=human_approved,
    )
    
    print("\nVALIDATION REPORT")
    print(json.dumps(validation, indent=2))

    evidence_dir = RESEARCH_ROOT / "evidence" / "executions"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    timestamp = executor.audit_log[0]["timestamp"]
    filename = timestamp.replace(":", "-")

    evidence_path = evidence_dir / f"MF-001_{filename}.json"

    report = {
        "case_id": "MF-001",
        "correction_type": "historical",
        "execution_evidence": executor.audit_log,
        "validation": validation,
    }

    with evidence_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print(f"\nEvidence saved: {evidence_path}")


if __name__ == "__main__":
    main()