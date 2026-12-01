"""Offline integration tests for MindForge AI."""

import unittest
from unittest.mock import patch

from mindforge.core import run_investigation


class TestCore(unittest.TestCase):

    def setUp(self):
        self.description = "Function crashes on empty input."
        self.source_code = "def first_item(items): return items[0]"
        self.error_message = "IndexError: list index out of range"

        self.record = {
            "id": "MF-001",
            "status": "approved",
        }

    def run_core(self, mode="semantic", **kwargs):
        return run_investigation(
            description=self.description,
            source_code=self.source_code,
            error_message=self.error_message,
            mode=mode,
            **kwargs,
        )

    @patch("mindforge.core.investigate")
    @patch("mindforge.core.retrieve")
    @patch("mindforge.core.load_knowledge")
    def test_baseline(self, mock_load, mock_retrieve, mock_investigate):
        mock_investigate.return_value = {
            "status": "pending_validation"
        }

        result = self.run_core(mode="baseline")

        mock_load.assert_not_called()
        mock_retrieve.assert_not_called()

        mock_investigate.assert_called_once_with(
            description=self.description,
            source_code=self.source_code,
            error_message=self.error_message,
            knowledge=[],
        )

        self.assertEqual(result["requested_mode"], "baseline")
        self.assertEqual(result["retrieval"]["method"], "none")
        self.assertEqual(result["status"], "pending_validation")

    @patch("mindforge.core.investigate")
    @patch("mindforge.core.retrieve")
    @patch("mindforge.core.load_knowledge")
    def test_lexical(self, mock_load, mock_retrieve, mock_investigate):
        mock_load.return_value = [self.record]

        mock_retrieve.return_value = {
            "method": "lexical",
            "fallback": False,
            "results": [
                {"record": self.record, "score": 0.5}
            ],
        }

        mock_investigate.return_value = {
            "status": "pending_validation"
        }

        result = self.run_core(mode="lexical")

        mock_load.assert_called_once()

        mock_retrieve.assert_called_once_with(
            query="\n".join([
                self.description,
                self.source_code,
                self.error_message,
            ]),
            records=[self.record],
            method="lexical",
            top_k=3,
            allow_fallback=False,
        )

        mock_investigate.assert_called_once_with(
            description=self.description,
            source_code=self.source_code,
            error_message=self.error_message,
            knowledge=[self.record],
        )

        self.assertEqual(result["retrieval"]["method"], "lexical")

    @patch("mindforge.core.investigate")
    @patch("mindforge.core.retrieve")
    @patch("mindforge.core.load_knowledge")
    def test_semantic(self, mock_load, mock_retrieve, mock_investigate):
        mock_load.return_value = [self.record]

        mock_retrieve.return_value = {
            "method": "semantic",
            "fallback": False,
            "results": [
                {"record": self.record, "score": 0.85}
            ],
        }

        mock_investigate.return_value = {
            "status": "pending_validation"
        }

        result = self.run_core(mode="semantic")

        self.assertEqual(
            mock_retrieve.call_args.kwargs["method"],
            "semantic",
        )

        self.assertEqual(
            mock_investigate.call_args.kwargs["knowledge"],
            [self.record],
        )

        self.assertEqual(result["requested_mode"], "semantic")
        self.assertEqual(result["retrieval"]["method"], "semantic")
        self.assertFalse(result["retrieval"]["fallback"])

    @patch("mindforge.core.investigate")
    @patch("mindforge.core.retrieve")
    @patch("mindforge.core.load_knowledge")
    def test_fallback(self, mock_load, mock_retrieve, mock_investigate):
        mock_load.return_value = [self.record]

        mock_retrieve.return_value = {
            "method": "lexical",
            "fallback": True,
            "error_type": "ConnectionError",
            "results": [
                {"record": self.record, "score": 0.5}
            ],
        }

        mock_investigate.return_value = {
            "status": "pending_validation"
        }

        result = self.run_core(
            mode="semantic",
            allow_fallback=True,
        )

        self.assertTrue(
            mock_retrieve.call_args.kwargs["allow_fallback"]
        )

        self.assertEqual(result["requested_mode"], "semantic")
        self.assertEqual(result["retrieval"]["method"], "lexical")
        self.assertTrue(result["retrieval"]["fallback"])

    def test_invalid_mode(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            self.run_core(mode="invalid")

    def test_invalid_top_k(self):
        with self.assertRaisesRegex(ValueError, "top_k"):
            self.run_core(top_k=0)

    def test_empty_description(self):
        with self.assertRaisesRegex(ValueError, "description"):
            run_investigation("", "", "")


if __name__ == "__main__":
    unittest.main()