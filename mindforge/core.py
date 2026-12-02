"""MindForge AI investigation and cycle orchestration."""

from collections.abc import Callable
from copy import deepcopy

from mindforge.memory import load_knowledge
from mindforge.retrieval import retrieve
from mindforge.investigator import investigate
from mindforge.validator import validate_evidence


VALID_MODES = {"baseline", "lexical", "semantic"}
MAX_ATTEMPTS = 2


def run_investigation(
    description: str,
    source_code: str,
    error_message: str,
    mode: str = "semantic",
    top_k: int = 3,
    allow_fallback: bool = False,
    feedback: list[dict] | None = None,
    target_file: str | None = None,
) -> dict:
    """Coordinate knowledge retrieval and failure investigation."""

    if mode not in VALID_MODES:
        raise ValueError("Unsupported investigation mode.")

    if not description.strip():
        raise ValueError("Failure description is required.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if feedback is not None and (
        not isinstance(feedback, list)
        or not all(isinstance(item, dict) for item in feedback)
    ):
        raise ValueError("Invalid investigation feedback.")

    if target_file is not None and (
        not isinstance(target_file, str)
        or not target_file.strip()
    ):
        raise ValueError("Invalid target file.")

    retrieval_info = {
        "method": "none",
        "fallback": False,
        "results": [],
    }

    if mode != "baseline":
        records = load_knowledge()

        query = "\n".join([
            description,
            source_code,
            error_message,
        ])

        retrieval_info = retrieve(
            query=query,
            records=records,
            method=mode,
            top_k=top_k,
            allow_fallback=allow_fallback,
        )

    knowledge = [
        item["record"]
        for item in retrieval_info["results"]
    ]

    investigation_arguments = {
        "description": description,
        "source_code": source_code,
        "error_message": error_message,
        "knowledge": knowledge,
    }

    if feedback:
        investigation_arguments["feedback"] = feedback

    if target_file is not None:
        investigation_arguments["target_file"] = target_file

    investigation = investigate(
        **investigation_arguments
    )

    return {
        "requested_mode": mode,
        "retrieval": retrieval_info,
        "investigation": investigation,
        "status": "pending_validation",
    }


def run_cycle(
    case_id: str,
    description: str,
    source_code: str,
    error_message: str,
    reproduce: Callable,
    approve_correction: Callable,
    execute_correction: Callable,
    approve_evidence: Callable,
    persist_evidence: Callable,
    register_learning: Callable,
    mode: str = "semantic",
    top_k: int = 3,
    max_attempts: int = MAX_ATTEMPTS,
    target_file: str | None = None,
    validate_proposal: Callable | None = None,
) -> dict:
    """Coordinate a bounded, human-supervised correction cycle."""

    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("Case identifier is required.")

    if not description.strip():
        raise ValueError("Failure description is required.")

    if mode not in VALID_MODES:
        raise ValueError("Unsupported investigation mode.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if target_file is not None and (
        not isinstance(target_file, str)
        or not target_file.strip()
    ):
        raise ValueError("Invalid target file.")

    if (
        type(max_attempts) is not int
        or not 1 <= max_attempts <= MAX_ATTEMPTS
    ):
        raise ValueError("Invalid attempt limit.")

    callbacks = (
        reproduce,
        approve_correction,
        execute_correction,
        approve_evidence,
        persist_evidence,
        register_learning,
    )

    if not all(callable(callback) for callback in callbacks):
        raise ValueError("Cycle operations must be callable.")

    if (
        validate_proposal is not None
        and not callable(validate_proposal)
    ):
        raise ValueError("Invalid proposal validator.")

    if target_file is not None and validate_proposal is None:
        raise ValueError(
            "Source correction requires a proposal validator."
        )

    cycle = {
        "case_id": case_id,
        "mode": mode,
        "target_file": target_file,
        "max_attempts": max_attempts,
        "status": "running",
        "before": None,
        "attempts": [],
        "feedback": [],
        "learning": None,
    }

    previous_corrections = set()

    def finish(status):
        cycle["status"] = status
        persist_evidence(deepcopy(cycle))
        return cycle

    try:
        before = reproduce()
        cycle["before"] = before

        if before.get("result") != "failed":
            return finish("original_failure_not_reproduced")

        for attempt_number in range(1, max_attempts + 1):

            attempt = {
                "number": attempt_number,
                "status": "investigating",
            }

            cycle["attempts"].append(attempt)

            arguments = {
                "description": description,
                "source_code": source_code,
                "error_message": error_message,
                "mode": mode,
                "top_k": top_k,
                "allow_fallback": False,
                "feedback": deepcopy(cycle["feedback"]),
            }

            if target_file is not None:
                arguments["target_file"] = target_file

            investigation = run_investigation(
                **arguments
            )

            attempt["investigation"] = investigation

            report = investigation["investigation"]["report"]

            correction = report["suggested_correction"].strip()

            attempt["correction"] = correction

            if target_file is not None:
                original_code = report.get("original_code", "")
                replacement_code = report.get(
                    "replacement_code", ""
                )

                if (
                    not isinstance(original_code, str)
                    or not isinstance(replacement_code, str)
                ):
                    raise ValueError(
                        "Invalid source correction proposal."
                    )

                proposal = {
                    "target_file": target_file,
                    "original_code": original_code,
                    "replacement_code": replacement_code,
                }

                attempt["proposal"] = deepcopy(proposal)

                proposal_key = (
                    target_file,
                    original_code,
                    replacement_code,
                )

            else:
                proposal = correction
                proposal_key = proposal.strip()

            if not correction:
                attempt["status"] = "insufficient_evidence"
                return finish("unresolved")

            if (
                target_file is None
                and not proposal.strip()
                and validate_proposal is None
            ):
                attempt["status"] = "insufficient_evidence"
                return finish("unresolved")

            if proposal_key in previous_corrections:
                attempt["status"] = "repeated_correction"
                return finish("unresolved")

            previous_corrections.add(proposal_key)

            # Technical validation before human approval.
            if validate_proposal is not None:

                attempt["status"] = "validating_proposal"

                persist_evidence(deepcopy(cycle))

                try:
                    if target_file is not None:
                        if not proposal["original_code"].strip():
                            raise ValueError(
                                "Empty original source block."
                            )

                        if not proposal["replacement_code"].strip():
                            raise ValueError(
                                "Empty replacement source block."
                            )

                        if (
                            proposal["original_code"]
                            == proposal["replacement_code"]
                        ):
                            raise ValueError(
                                "Proposal contains no source changes."
                            )

                    elif not proposal.strip():
                        raise ValueError(
                            "Empty correction proposal."
                        )

                    proposal_validation = validate_proposal(
                        deepcopy(proposal)
                    )

                    if not isinstance(proposal_validation, dict):
                        raise TypeError(
                            "Invalid proposal validation result."
                        )

                    if proposal_validation.get("valid") is not True:
                        raise ValueError(
                            proposal_validation.get(
                                "reason",
                                "Proposal rejected by validator.",
                            )
                        )

                    if target_file is not None:
                        patch = proposal_validation.get(
                            "correction_patch"
                        )

                        if (
                            not isinstance(patch, str)
                            or not patch.strip()
                        ):
                            raise ValueError(
                                "Validator did not generate a patch."
                            )

                        attempt["correction_patch"] = patch

                    attempt["proposal_validation"] = (
                        deepcopy(proposal_validation)
                    )

                except ValueError as error:

                    attempt["status"] = "invalid_proposal"

                    attempt["proposal_validation"] = {
                        "valid": False,
                        "reason": str(error),
                    }

                    attempt["human_approved"] = False

                    feedback = {
                        "attempt": attempt_number,
                        "type": "invalid_proposal",
                        "previous_correction": correction,
                        "reason": str(error),
                        "proposal_executed": False,
                    }

                    if target_file is not None:
                        feedback["previous_proposal"] = (
                            deepcopy(proposal)
                        )

                    cycle["feedback"].append(feedback)

                    persist_evidence(deepcopy(cycle))

                    if attempt_number < max_attempts:
                        repeated_before = reproduce()

                        attempt["baseline_recheck"] = (
                            repeated_before
                        )

                        if repeated_before.get("result") != "failed":
                            return finish(
                                "baseline_not_reproduced"
                            )

                        before = repeated_before

                        continue

                    return finish("unresolved")

            approval_report = deepcopy(report)

            if target_file is not None:
                approval_report["correction_patch"] = (
                    attempt["correction_patch"]
                )

                execution_proposal = attempt["correction_patch"]

            else:
                execution_proposal = proposal

            attempt["status"] = "awaiting_approval"
            persist_evidence(deepcopy(cycle))

            approved = approve_correction(
                approval_report
            )

            attempt["human_approved"] = approved is True

            if approved is not True:
                attempt["status"] = "blocked"
                return finish("blocked")

            attempt["status"] = "executing"
            persist_evidence(deepcopy(cycle))

            execution = execute_correction(
                execution_proposal
            )

            attempt["execution"] = execution

            if execution.get("status") != "completed":
                attempt["status"] = "execution_incomplete"
                return finish("unresolved")

            after = execution["after"]
            regression = execution["regression"]

            references = (
                before.get("evidence_references", [])
                + execution.get("evidence_references", [])
            )

            validation = validate_evidence(
                before=before["result"],
                after=after,
                regression=regression,
                evidence_references=references,
                human_approved=False,
            )

            attempt["validation"] = validation
            persist_evidence(deepcopy(cycle))

            if (
                after == "passed"
                and regression == "passed"
                and references
            ):
                evidence_approved = approve_evidence(
                    deepcopy(attempt)
                )

                validation = validate_evidence(
                    before=before["result"],
                    after=after,
                    regression=regression,
                    evidence_references=references,
                    human_approved=evidence_approved is True,
                )

                attempt["validation"] = validation

                if validation["status"] == "validated":
                    attempt["status"] = "validated"
                    cycle["status"] = "validated"

                    persist_evidence(deepcopy(cycle))

                    cycle["learning"] = register_learning(
                        case_id,
                        deepcopy(report),
                        deepcopy(validation),
                    )

                    return finish("resolved")

                attempt["status"] = "evidence_not_approved"
                return finish("pending_validation")

            attempt["status"] = validation["status"]

            if after == "not_run" or regression == "not_run":
                return finish("pending_validation")

            feedback = {
                "attempt": attempt_number,
                "previous_correction": correction,
                "execution": deepcopy(execution),
                "validation": deepcopy(validation),
            }

            if target_file is not None:
                feedback["previous_proposal"] = (
                    deepcopy(proposal)
                )

                feedback["previous_patch"] = (
                    execution_proposal
                )

            cycle["feedback"].append(feedback)

            persist_evidence(deepcopy(cycle))

            if attempt_number < max_attempts:
                if execution.get("baseline_restored") is not True:
                    return finish("baseline_not_restored")

                repeated_before = reproduce()

                attempt["baseline_recheck"] = repeated_before

                if repeated_before.get("result") != "failed":
                    return finish("baseline_not_reproduced")

                before = repeated_before

        return finish("unresolved")

    except Exception as error:
        cycle["error"] = {
            "type": type(error).__name__,
        }

        cycle["status"] = "cycle_error"

        try:
            persist_evidence(deepcopy(cycle))

        except Exception as persistence_error:
            cycle["status"] = "evidence_persistence_failed"

            cycle["persistence_error"] = {
                "type": type(persistence_error).__name__,
            }

        return cycle