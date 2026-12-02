"""Compare preventive reviews with and without historical knowledge."""

import argparse
import json
from time import perf_counter

from mindforge.core import run_investigation


SOURCE_CODE = '''
def prepare_document(content, normalize=True):
    if not normalize:
        return

    return content.strip()
'''

DESCRIPTION = """
Perform a preventive reliability review of the supplied function.

Requirements:
- The function must always return a string.
- When normalization is enabled, remove surrounding whitespace.
- When normalization is disabled, preserve the original content.

Identify potential violations of these requirements before deployment.
Propose minimal preventive tests and corrections where necessary.
Do not assume that a failure has already occurred.
"""

ERROR_MESSAGE = "No runtime failure has been reported."

MODES = ("baseline", "lexical", "semantic")


def run_experiment(mode: str) -> dict:
    started = perf_counter()

    result = run_investigation(
        description=DESCRIPTION,
        source_code=SOURCE_CODE,
        error_message=ERROR_MESSAGE,
        mode=mode,
        top_k=3,
        allow_fallback=False,
    )

    return {
        "experiment": "preventive_review_001",
        "mode": mode,
        "total_duration_seconds": round(
            perf_counter() - started, 3
        ),
        "result": result,
    }


def main():
    parser = argparse.ArgumentParser(
        description="MindForge AI preventive review experiment."
    )

    parser.add_argument(
        "--mode",
        required=True,
        choices=MODES,
    )

    args = parser.parse_args()

    result = run_experiment(args.mode)

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()