"""MindForge AI investigation orchestration."""

from mindforge.memory import load_knowledge
from mindforge.retrieval import retrieve
from mindforge.investigator import investigate


VALID_MODES = {"baseline", "lexical", "semantic"}


def run_investigation(
    description: str,
    source_code: str,
    error_message: str,
    mode: str = "semantic",
    top_k: int = 3,
    allow_fallback: bool = False,
) -> dict:
    """Coordinate knowledge retrieval and failure investigation."""

    if mode not in VALID_MODES:
        raise ValueError("Unsupported investigation mode.")

    if not description.strip():
        raise ValueError("Failure description is required.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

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

    investigation = investigate(
        description=description,
        source_code=source_code,
        error_message=error_message,
        knowledge=knowledge,
    )

    return {
        "requested_mode": mode,
        "retrieval": retrieval_info,
        "investigation": investigation,
        "status": "pending_validation",
    }