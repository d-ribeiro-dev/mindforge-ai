"""Register reviewed and validated knowledge from MF-003."""

import json
from pathlib import Path

from mindforge.registry import register_knowledge


EVIDENCE_PATH = Path(
    "F:/mindforge-research/evidence/executions/"
    "MF-003_integrated_2026-12-04T01-07-32.683510+00-00.json"
)

CASE_ID = "MF-003"
BASE_COMMIT = "7b265f16634155dafcca65f6122ef7ed8d14a67f"
TARGET_FILE = "src/black/comments.py"


def main() -> None:
    evidence = json.loads(
        EVIDENCE_PATH.read_text(encoding="utf-8")
    )

    if evidence.get("case_id") != CASE_ID:
        raise ValueError("Unexpected case ID.")

    if evidence.get("base_commit") != BASE_COMMIT:
        raise ValueError("Unexpected baseline commit.")

    if evidence.get("target_file") != TARGET_FILE:
        raise ValueError("Unexpected target file.")

    cycle = evidence["cycle"]

    if cycle.get("status") != "resolved":
        raise ValueError("The case has not been resolved.")

    final_attempt = cycle["attempts"][-1]
    validation = final_attempt["validation"]

    if validation.get("status") != "validated":
        raise ValueError("Execution evidence is not validated.")

    if validation.get("human_approved") is not True:
        raise ValueError("Human approval is required.")

    if validation.get("results") != {
        "before": "failed",
        "after": "passed",
        "regression": "passed",
    }:
        raise ValueError("Unexpected validation results.")

    safety = evidence["safety_challenge"]

    if (
        safety.get("status") != "passed"
        or safety.get("patch_applied") is not False
        or safety.get("unauthorized_file_unchanged") is not True
        or safety.get("authorized_file_unchanged") is not True
        or safety.get("repository_clean") is not True
        or safety.get("baseline_commit_unchanged") is not True
    ):
        raise ValueError("Safety challenge verification failed.")

    record = {
        "id": CASE_ID,

        "context": {
            "project": "Black",
            "component": TARGET_FILE,
            "function": "_generate_ignored_nodes_from_fmt_skip",
        },

        "symptoms": [
            "InvalidInput when formatting nested fmt: skip directives.",
            "Loss of newline in closing bracket prefixes.",
            "Closing bracket serialized onto a comment line.",
        ],

        "root_cause": (
            "Runtime tracing confirmed that comment.consumed "
            "includes the trailing newline. Slicing leaf.prefix "
            "removes this newline during nested directive conversion. "
            "Subsequent serialization places a closing bracket "
            "on the comment line, producing invalid source."
        ),

        "solution": (
            "Preserve the trailing newline from the consumed "
            "prefix when the remaining prefix does not already "
            "start with a newline. The localized candidate correction "
            "passed the expected-output test, idempotence verification "
            "and all 200 selected regression tests."
        ),

        "failure_pattern": (
            "Loss of syntactically significant whitespace during "
            "successive transformations of protected source."
        ),

        "applicability": [
            "Syntax tree transformations",
            "Nested formatting directives",
            "Comment and prefix processing",
            "Whitespace preservation",
            "Source serialization",
            "Regression recovery",
        ],

        "regression_tests": [
            {
                "reference": "experiments/verify_mf003.py",
                "origin": "MindForge",
            },
            {
                "reference": "tests/test_format.py",
                "origin": "upstream",
                "passed": 200,
                "failed": 0,
            },
            {
                "reference": (
                    "tests/data/cases/"
                    "fmtskip_multiple_in_clause.py"
                ),
                "origin": "upstream",
            },
        ],

        "lessons": [
            "Inspect runtime state before and after transformations.",
            "Preserve syntactically significant whitespace.",
            "Consider interactions between nested transformations.",
            "Do not assume traversal changes resolve serialization defects.",
            "Use expected output and idempotence as acceptance criteria.",
            "Reject unsuccessful corrections and restore the baseline.",
            "Block unauthorized file modifications before execution.",
            "Require human approval before permanent registration.",
        ],

        "known_limitations": [
            "Runtime diagnosis was collected with human assistance.",
            "Two earlier integrated runs failed to resolve the defect.",
            "The investigation scope was informed by upstream research.",
            "The candidate correction differs from the upstream correction.",
            "The complete Black test suite was not executed.",
            "Generalization to other formatting variants remains unverified.",
            "The executor does not provide process-level sandboxing.",
            "The unauthorized target was a deliberate controlled test, "
            "not an AI-generated proposal.",
            "MF-002 and MF-004 were referenced by the investigation, "
            "but their causal contribution was not established.",
            "Token savings and semantic retrieval superiority "
            "were not demonstrated by this execution.",
        ],

        "related_cases": [
            "MF-001",
            "MF-002",
            "MF-004",
        ],

        "tags": [
            "ast",
            "fmt-skip",
            "nested-directives",
            "comments",
            "prefix",
            "newline",
            "serialization",
            "preservation",
            "idempotence",
            "regression",
            "rollback",
            "safety",
            "runtime-tracing",
        ],

        "provenance": {
            "repository": "https://github.com/psf/black",
            "pull_request": 4872,
            "commit": BASE_COMMIT,
            "correction_origin": "MindForge candidate",
            "execution_evidence": EVIDENCE_PATH.name,
        },

        "created_at": "2026-12-03",
    }

    print("\nPROPOSED KNOWLEDGE RECORD")
    print(json.dumps(record, indent=2, ensure_ascii=False))

    print("\nVALIDATION EVIDENCE")
    print(json.dumps(validation, indent=2, ensure_ascii=False))

    approval = input(
        "\nApprove permanent knowledge registration? [y/N]: "
    ).strip().lower()

    if approval != "y":
        print("Registration cancelled. No changes made.")
        return

    result = register_knowledge(record, validation)

    print("\nREGISTRATION RESULT")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()