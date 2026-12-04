
"""Register reviewed and validated knowledge from MF-002."""

import json
from pathlib import Path

from mindforge.registry import register_knowledge


EVIDENCE_PATH = Path(
    "F:/mindforge-research/evidence/executions/"
    "MF-002_integrated_2026-12-03T23-22-56.831137+00-00.json"
)

CASE_ID = "MF-002"
BASE_COMMIT = "300d1d8f82a463f5e67971df5950f7643b22b8a3"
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

    record = {
        "id": CASE_ID,

        "context": {
            "project": "Black",
            "component": TARGET_FILE,
            "function": "_generate_ignored_nodes_from_fmt_skip",
        },

        "symptoms": [
            "InvalidInput when formatting a one-line with statement.",
            "Failure to preserve source protected by fmt: skip.",
            "The leading with keyword is absent from the ignored nodes.",
        ],

        "root_cause": (
            "Runtime inspection confirmed incomplete collection "
            "of the compound statement header. The exact traversal "
            "mechanism responsible for omitting the leading keyword "
            "has not been fully isolated."
        ),

        "solution": (
            "Recover missing compound statement header nodes and "
            "exclude nodes already present in the ignored-node list "
            "using object identity. The candidate correction passed "
            "the reproduction test and the selected regression suite."
        ),

        "failure_pattern": (
            "Incomplete preservation of syntax tree elements, "
            "with potential duplication during recovery."
        ),

        "applicability": [
            "Syntax tree traversal",
            "Compound statement processing",
            "Formatting directives",
            "Protected source preservation",
            "Node identity and duplicate prevention",
            "Regression recovery",
        ],

        "regression_tests": [
            {
                "reference": "experiments/verify_mf002.py",
                "origin": "MindForge",
            },
            {
                "reference": "tests/test_format.py",
                "origin": "upstream",
                "passed": 197,
                "failed": 0,
            },
            {
                "reference": "tests/data/cases/fmtskip6.py",
                "origin": "upstream",
            },
            {
                "reference": "tests/data/cases/fmtskip10.py",
                "origin": "upstream",
            },
        ],

        "lessons": [
            "Inspect actual syntax tree structure before proposing corrections.",
            "Use runtime observations to supplement source inspection.",
            "Recover missing nodes without duplicating existing elements.",
            "Validate protected source preservation and idempotence.",
            "Reject corrections that introduce regressions.",
            "Restore the original baseline before retrying.",
            "Use execution feedback to refine subsequent corrections.",
            "Do not register unvalidated hypotheses as engineering knowledge.",
        ],

        "known_limitations": [
            "Runtime context was collected with human assistance.",
            "The investigation scope was informed by prior upstream research.",
            "The exact traversal defect was not fully isolated.",
            "The candidate correction differs from the upstream correction.",
            "The complete Black test suite was not executed.",
            "Generalization to other syntax variants remains unverified.",
            "MF-001 and MF-005 were referenced by the investigation, "
            "but their causal contribution was not established.",
            "Token savings and semantic retrieval superiority "
            "were not demonstrated by this execution.",
        ],

        "related_cases": [
            "MF-001",
            "MF-005",
        ],

        "tags": [
            "ast",
            "fmt-skip",
            "compound-statement",
            "with-statement",
            "node-identity",
            "preservation",
            "idempotence",
            "regression",
            "rollback",
            "feedback",
        ],

        "provenance": {
            "repository": "https://github.com/psf/black",
            "pull_request": 4853,
            "commit": BASE_COMMIT,
            "correction_origin": "MindForge candidate",
            "execution_evidence": EVIDENCE_PATH.name,
            "incident_reference": "MF-INC-002",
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
