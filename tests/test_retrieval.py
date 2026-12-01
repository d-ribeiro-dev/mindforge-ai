"""Offline tests for engineering knowledge retrieval."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import numpy as np

from mindforge.memory import load_knowledge
from mindforge.retrieval import lexical_search, retrieve
from mindforge.semantic import encode, semantic_search


class TestRetrieval(unittest.TestCase):

    def setUp(self):
        self.records = load_knowledge()
        self.query = "comments removed before formatting blocks"

    def test_memory_loading(self):
        ids = [record["id"] for record in self.records]

        self.assertIn("MF-001", ids)
        self.assertIn("MF-004", ids)
        self.assertEqual(len(ids), len(set(ids)))

    def test_lexical_ranking(self):
        results = lexical_search(self.query, self.records)

        self.assertTrue(results)
        self.assertEqual(results[0]["record"]["id"], "MF-004")

    def test_lexical_empty_query(self):
        self.assertEqual(lexical_search("", self.records), [])

    def test_lexical_top_k(self):
        results = lexical_search(self.query, self.records, top_k=1)

        self.assertEqual(len(results), 1)

    def test_embedding_cache(self):
        client = Mock()
        client.encode.return_value = {"dense": [1.0] * 1024}

        with TemporaryDirectory() as directory:
            with patch("mindforge.cache.CACHE_DIR", Path(directory)):
                first = encode(client, "cache test")
                second = encode(client, "cache test")

                self.assertEqual(client.encode.call_count, 1)
                np.testing.assert_array_equal(first, second)

    def test_invalid_embedding(self):
        client = Mock()
        client.encode.return_value = {"dense": [0.0] * 1024}

        with TemporaryDirectory() as directory:
            with patch("mindforge.cache.CACHE_DIR", Path(directory)):
                with self.assertRaises(ValueError):
                    encode(client, "invalid vector")

    def test_semantic_ranking(self):
        query_vector = np.zeros(1024, dtype=np.float32)
        query_vector[0] = 1.0

        unrelated_vector = np.zeros(1024, dtype=np.float32)
        unrelated_vector[1] = 1.0

        records = [
            {"id": "A"},
            {"id": "B"},
        ]

        with patch(
            "mindforge.semantic.encode",
            side_effect=[
                query_vector,
                unrelated_vector,
                query_vector,
            ],
        ):
            with patch(
                "mindforge.retrieval.knowledge_text",
                side_effect=["unrelated", "related"],
            ):
                results = semantic_search(
                    Mock(), "query", records
                )

        self.assertEqual(results[0]["record"]["id"], "B")

    def test_fallback_enabled(self):
        with patch(
            "mindforge.semantic.create_client",
            side_effect=ConnectionError("Service unavailable"),
        ):
            result = retrieve(
                self.query,
                self.records,
                allow_fallback=True,
            )

        self.assertTrue(result["fallback"])
        self.assertEqual(result["method"], "lexical")
        self.assertEqual(result["error_type"], "ConnectionError")

    def test_fallback_disabled(self):
        with patch(
            "mindforge.semantic.create_client",
            side_effect=ConnectionError("Service unavailable"),
        ):
            with self.assertRaises(ConnectionError):
                retrieve(
                    self.query,
                    self.records,
                    allow_fallback=False,
                )


if __name__ == "__main__":
    unittest.main()