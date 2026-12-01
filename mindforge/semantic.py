"""Semantic retrieval using SIE."""

import os

import numpy as np
from sie_sdk import SIEClient

from mindforge.cache import load_embedding, save_embedding

MODEL = "BAAI/bge-m3"
BASE_URL = "https://api.superlinked.com"


def create_client() -> SIEClient:
    """Create an authenticated SIE client."""

    return SIEClient(
        api_key=os.environ["SIE_API_KEY"],
        base_url=BASE_URL,
    )


def encode(client: SIEClient, text: str) -> np.ndarray:
    """Convert text into a normalized semantic vector."""

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    cached = load_embedding(MODEL, text)

    if cached is not None:
        return cached

    result = client.encode(MODEL, {"text": text})
    vector = np.asarray(result["dense"], dtype=np.float32)

    if vector.shape != (1024,):
        raise ValueError("Invalid embedding dimensions.")

    if not np.all(np.isfinite(vector)):
        raise ValueError("Embedding contains invalid values.")

    norm = np.linalg.norm(vector)

    if not np.isfinite(norm) or norm == 0:
        raise ValueError("Invalid embedding norm.")

    vector = vector / norm

    save_embedding(MODEL, text, vector)

    return vector
def semantic_search(
    client: SIEClient,
    query: str,
    records: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """Rank engineering knowledge by semantic similarity."""

    from mindforge.retrieval import knowledge_text

    if not query.strip() or top_k <= 0 or not records:
        return []

    query_vector = encode(client, query)
    results = []

    for record in records:
        record_vector = encode(
            client,
            knowledge_text(record),
        )

        score = float(
            np.dot(query_vector, record_vector)
        )

        results.append({
            "record": record,
            "score": score,
            "method": "semantic",
        })

    results.sort(
        key=lambda item: (
            -item["score"],
            item["record"]["id"],
        )
    )

    return results[:top_k]