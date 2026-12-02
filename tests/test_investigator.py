"""Offline tests for the MindForge AI investigator."""

import json
import unittest
from unittest.mock import patch

from mindforge.investigator import investigate


def valid_report():
    return {
        "summary": "Unsafe index access.",
        "hypotheses": [],
        "evidence": [],
        "knowledge_references": [],
        "proposed_tests": [],
        "suggested_correction": "Validate input before indexing.",
        "uncertainties": [],
    }


def mock_response(report, finish_reason="stop"):
    return {
        "id": "test-request",
        "choices": [
            {
                "finish_reason": finish_reason,
                "message": {
                    "content": json.dumps(report)
                },
            }
        ],
        "usage": {
            "prompt_tokens": 50,
            "completion_tokens": 50,
            "total_tokens": 100,
        },
    }


class TestInvestigator(unittest.TestCase):

    def run_investigation(self, knowledge=None, feedback=None):
        return investigate(
            "Function crashes on empty input.",
            "def first_item(items): return items[0]",
            "IndexError: list index out of range",
            knowledge if knowledge is not None else [],
            feedback=feedback,
        )

    @patch("mindforge.investigator.create_client")
    def test_valid_report(self, mock_client):
        report = valid_report()
        report["knowledge_references"] = ["MF-001"]

        mock_client.return_value.chat_completions.return_value = (
            mock_response(report)
        )

        result = self.run_investigation(
            [{"id": "MF-001"}]
        )

        self.assertEqual(result["status"], "pending_validation")
        self.assertEqual(result["report"], report)
        self.assertEqual(result["usage"]["total_tokens"], 100)
        self.assertEqual(result["request_id"], "test-request")

    @patch("mindforge.investigator.create_client")
    def test_empty_description(self, mock_client):
        with self.assertRaises(ValueError):
            investigate(" ", "", "", [])

        mock_client.assert_not_called()

    @patch("mindforge.investigator.create_client")
    def test_incomplete_response(self, mock_client):
        mock_client.return_value.chat_completions.return_value = (
            mock_response(valid_report(), finish_reason="length")
        )

        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.run_investigation()

    @patch("mindforge.investigator.create_client")
    def test_invalid_json(self, mock_client):
        response = mock_response(valid_report())
        response["choices"][0]["message"]["content"] = "invalid JSON"

        mock_client.return_value.chat_completions.return_value = response

        with self.assertRaises(json.JSONDecodeError):
            self.run_investigation()

    @patch("mindforge.investigator.create_client")
    def test_missing_required_field(self, mock_client):
        report = valid_report()
        del report["hypotheses"]

        mock_client.return_value.chat_completions.return_value = (
            mock_response(report)
        )

        with self.assertRaisesRegex(ValueError, "hypotheses"):
            self.run_investigation()

    @patch("mindforge.investigator.create_client")
    def test_unknown_knowledge_reference(self, mock_client):
        report = valid_report()
        report["knowledge_references"] = ["MF-999"]

        mock_client.return_value.chat_completions.return_value = (
            mock_response(report)
        )

        with self.assertRaisesRegex(ValueError, "Unknown knowledge reference"):
            self.run_investigation([{"id": "MF-001"}])

    @patch("mindforge.investigator.create_client")
    def test_model_configuration(self, mock_client):
        mock_chat = mock_client.return_value.chat_completions
        mock_chat.return_value = mock_response(valid_report())

        result = self.run_investigation()

        mock_chat.assert_called_once()
        arguments = mock_chat.call_args.kwargs

        self.assertEqual(
            arguments["model"],
            "deepseek-ai/DeepSeek-V4.1-Flash-1017",
        )
        self.assertEqual(
            arguments["extra_body"]["reasoning_effort"],
            "none",
        )
        self.assertEqual(
            arguments["response_format"],
            {"type": "json_object"},
        )
        self.assertEqual(
            result["model"],
            arguments["model"],
        )
        self.assertEqual(result["reasoning_effort"], "none")

    @patch("mindforge.investigator.create_client")
    def test_execution_metadata(self, mock_client):
        response = mock_response(valid_report())

        metadata = {
            "id": "execution-test",
            "served_by": "remote",
            "upstream": "sie-relay",
            "credits_debited": 3,
            "execution_identity_sha256": "test-identity",
            "execution_binding_sha256": "test-binding",
        }

        response["request"] = metadata

        mock_client.return_value.chat_completions.return_value = (
            response
        )

        result = self.run_investigation()

        self.assertEqual(
            result["execution_metadata"],
            metadata,
        )
        self.assertEqual(
            result["request_id"],
            "test-request",
        )

    @patch("mindforge.investigator.create_client")
    def test_missing_execution_metadata(self, mock_client):
        mock_client.return_value.chat_completions.return_value = (
            mock_response(valid_report())
        )

        result = self.run_investigation()

        self.assertEqual(result["execution_metadata"], {})
        self.assertEqual(result["status"], "pending_validation")

    @patch("mindforge.investigator.create_client")
    def test_feedback_included(self, mock_client):
        mock_chat = mock_client.return_value.chat_completions
        mock_chat.return_value = mock_response(valid_report())

        feedback = [
            {
                "attempt": 1,
                "status": "rejected",
                "reason": "Regression test failed.",
                "execution": {
                    "exit_code": 1,
                    "stdout": "FAIL: Unexpected result.",
                },
            }
        ]

        result = self.run_investigation(
            knowledge=[{"id": "MF-001"}],
            feedback=feedback,
        )

        mock_chat.assert_called_once()

        messages = mock_chat.call_args.kwargs["messages"]
        context = json.loads(messages[1]["content"])

        self.assertEqual(
            context["execution_feedback"],
            feedback,
        )
        self.assertEqual(
            context["historical_knowledge"],
            [{"id": "MF-001"}],
        )
        self.assertEqual(
            result["status"],
            "pending_validation",
        )

    @patch("mindforge.investigator.create_client")
    def test_empty_feedback(self, mock_client):
        mock_chat = mock_client.return_value.chat_completions
        mock_chat.return_value = mock_response(valid_report())

        for feedback in (None, []):
            with self.subTest(feedback=feedback):
                self.run_investigation(feedback=feedback)

                messages = mock_chat.call_args.kwargs["messages"]
                context = json.loads(messages[1]["content"])

                self.assertNotIn(
                    "execution_feedback",
                    context,
                )

    @patch("mindforge.investigator.create_client")
    def test_invalid_feedback_type(self, mock_client):
        with self.assertRaisesRegex(
            ValueError,
            "Invalid investigation feedback",
        ):
            self.run_investigation(
                feedback="Invalid feedback"
            )

        mock_client.assert_not_called()

    @patch("mindforge.investigator.create_client")
    def test_invalid_feedback_item(self, mock_client):
        with self.assertRaisesRegex(
            ValueError,
            "Invalid investigation feedback",
        ):
            self.run_investigation(
                feedback=[{"attempt": 1}, "Invalid item"]
            )

        mock_client.assert_not_called()


if __name__ == "__main__":
    unittest.main()