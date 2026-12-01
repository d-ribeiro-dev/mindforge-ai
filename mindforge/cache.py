"""Local embedding cache."""

import hashlib
import json
from pathlib import Path

import numpy as np

CACHE_DIR = Path(__file__).resolve().parent.parent / ".cache"


def cache_key(model: str, text: str) -> str:
    """Generate a unique key for model and content."""

    payload = json.dumps(
        [model, text],
        ensure_ascii=False,
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


def load_embedding(model: str, text: str):
    """Load a previously cached embedding."""

    path = CACHE_DIR / f"{cache_key(model, text)}.npy"

    if not path.exists():
        return None

    try:
        vector = np.load(path, allow_pickle=False)

        if vector.shape != (1024,):
            return None

        if not np.all(np.isfinite(vector)):
            return None

        if not np.isclose(np.linalg.norm(vector), 1.0):
            return None

        return vector

    except (OSError, ValueError, EOFError):
        return None


def save_embedding(
    model: str,
    text: str,
    vector: np.ndarray,
) -> None:
    """Store an embedding locally."""

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    path = CACHE_DIR / f"{cache_key(model, text)}.npy"

    np.save(path, vector, allow_pickle=False)