"""Engineering knowledge retrieval."""

import re


def knowledge_text(record: dict) -> str:
    """Build searchable text from engineering knowledge."""

    fields = [
        *record["context"].values(),
        *record["symptoms"],
        record["root_cause"],
        record["failure_pattern"],
        *record["applicability"],
        *record["lessons"],
        *record["tags"],
    ]

    return " ".join(fields)


def tokenize(text: str) -> set[str]:
    """Normalize text into searchable terms."""

    return set(re.findall(r"\w+", text.lower()))


def lexical_search(
    query: str,
    records: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """Rank knowledge by lexical similarity."""

    query_terms = tokenize(query)
    results = []

    if not query_terms or top_k <= 0:
        return results

    for record in records:
        terms = tokenize(knowledge_text(record))
        union = query_terms | terms

        score = len(query_terms & terms) / len(union)

        if score > 0:
            results.append({
                "record": record,
                "score": score,
                "method": "lexical",
            })

    results.sort(
        key=lambda item: (-item["score"], item["record"]["id"])
    )

    return results[:top_k]

def retrieve(
    query: str,
    records: list[dict],
    method: str = "semantic",
    top_k: int = 3,
    allow_fallback: bool = False,
) -> dict:
    """Retrieve knowledge with explicit fallback control."""

    if method == "lexical":
        return {
            "method": "lexical",
            "fallback": False,
            "results": lexical_search(query, records, top_k),
        }

    if method != "semantic":
        raise ValueError("Unsupported retrieval method.")

    from mindforge.semantic import create_client, semantic_search

    try:
        results = semantic_search(
            create_client(), query, records, top_k
        )

        return {
            "method": "semantic",
            "fallback": False,
            "results": results,
        }

    except Exception as error:
        if not allow_fallback:
            raise

        return {
            "method": "lexical",
            "fallback": True,
            "error_type": type(error).__name__,
            "results": lexical_search(query, records, top_k),
        }