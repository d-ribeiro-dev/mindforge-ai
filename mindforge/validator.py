"""Deterministic validation of reviewed execution evidence."""

VALID_RESULTS = {"passed", "failed", "not_run"}


def validate_evidence(
    before: str,
    after: str,
    regression: str,
    evidence_references: list[str],
    human_approved: bool = False,
) -> dict:
    """Evaluate manually collected and reviewed test evidence."""

    results = {
        "before": before,
        "after": after,
        "regression": regression,
    }

    for name, result in results.items():
        if result not in VALID_RESULTS:
            raise ValueError(f"Invalid test result: {name}")

    if not isinstance(evidence_references, list):
        raise ValueError("Evidence references must be a list.")

    for reference in evidence_references:
        if not isinstance(reference, str) or not reference.strip():
            raise ValueError("Invalid evidence reference.")

    if not isinstance(human_approved, bool):
        raise ValueError("Human approval must be a boolean.")

    status = "pending_validation"
    reasons = []

    if before == "passed":
        reasons.append("Original failure was not reproduced.")

    if after == "failed":
        reasons.append("Proposed correction failed.")

    if regression == "failed":
        reasons.append("Regression tests failed.")

    if reasons:
        status = "rejected"

    else:
        if before == "not_run":
            reasons.append("Original failure reproduction is pending.")

        if after == "not_run":
            reasons.append("Correction verification is pending.")

        if regression == "not_run":
            reasons.append("Regression verification is pending.")

        if not evidence_references:
            reasons.append("Execution evidence is missing.")

        if not human_approved:
            reasons.append("Human approval is pending.")

        if not reasons:
            status = "validated"
            reasons.append("Reviewed execution evidence meets validation criteria.")

    return {
        "status": status,
        "results": results,
        "evidence_references": evidence_references,
        "human_approved": human_approved,
        "reasons": reasons,
        "validation_method": "manual_review",
    }