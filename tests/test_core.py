"""Offline integration tests for MindForge AI."""

import unittest
from copy import deepcopy
from unittest.mock import Mock, patch

from mindforge.core import run_investigation, run_cycle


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


class TestCycle(unittest.TestCase):

    def setUp(self):
        self.events = []
        self.snapshots = []

        self.reproduce = Mock(return_value={
            "result": "failed",
            "evidence_references": ["before-test"],
        })

        self.approve_correction = Mock(return_value=True)

        self.execute_correction = Mock(return_value={
            "status": "completed",
            "after": "passed",
            "regression": "passed",
            "evidence_references": [
                "after-test",
                "regression-test",
            ],
        })

        self.approve_evidence = Mock(return_value=True)

        self.persist_evidence = Mock(
            side_effect=self.save_snapshot
        )

        self.register_learning = Mock(
            side_effect=self.save_learning
        )

    def save_snapshot(self, cycle):
        self.snapshots.append(deepcopy(cycle))
        self.events.append(
            ("persist", cycle["status"])
        )

    def save_learning(self, case_id, report, validation):
        self.events.append(
            ("register", validation["status"])
        )

        return {
            "status": "registered",
            "case_id": case_id,
        }

    def investigation_result(self, correction):
        return {
            "requested_mode": "semantic",
            "retrieval": {
                "method": "semantic",
                "fallback": False,
                "results": [],
            },
            "investigation": {
                "report": {
                    "suggested_correction": correction,
                    "knowledge_references": [],
                },
            },
            "status": "pending_validation",
        }

    def failed_execution(self, restored=True):
        return {
            "status": "completed",
            "after": "failed",
            "regression": "passed",
            "evidence_references": [
                "failed-correction",
            ],
            "baseline_restored": restored,
        }

    def run_test_cycle(self, **kwargs):
        return run_cycle(
            case_id="TEST-001",
            description="Function crashes on empty input.",
            source_code="def first_item(items): return items[0]",
            error_message="IndexError",
            reproduce=self.reproduce,
            approve_correction=self.approve_correction,
            execute_correction=self.execute_correction,
            approve_evidence=self.approve_evidence,
            persist_evidence=self.persist_evidence,
            register_learning=self.register_learning,
            **kwargs,
        )

    @patch("mindforge.core.run_investigation")
    def test_successful_cycle(self, mock_investigate):
        mock_investigate.return_value = (
            self.investigation_result("Validate input.")
        )

        result = self.run_test_cycle()

        self.assertEqual(result["status"], "resolved")
        self.assertEqual(len(result["attempts"]), 1)

        self.assertEqual(
            result["attempts"][0]["validation"]["status"],
            "validated",
        )

        self.assertEqual(
            result["learning"]["status"],
            "registered",
        )

        self.reproduce.assert_called_once()
        self.approve_correction.assert_called_once()
        self.execute_correction.assert_called_once_with(
            "Validate input."
        )
        self.approve_evidence.assert_called_once()
        self.register_learning.assert_called_once()

    @patch("mindforge.core.run_investigation")
    def test_original_failure_not_reproduced(self, mock_investigate):
        self.reproduce.return_value = {
            "result": "passed",
            "evidence_references": ["before-test"],
        }

        result = self.run_test_cycle()

        self.assertEqual(
            result["status"],
            "original_failure_not_reproduced",
        )

        mock_investigate.assert_not_called()
        self.execute_correction.assert_not_called()
        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_unauthorized_correction_blocked(self, mock_investigate):
        mock_investigate.return_value = (
            self.investigation_result("Validate input.")
        )

        self.approve_correction.return_value = False

        result = self.run_test_cycle()

        self.assertEqual(result["status"], "blocked")

        self.assertFalse(
            result["attempts"][0]["human_approved"]
        )

        self.execute_correction.assert_not_called()
        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_feedback_reaches_next_attempt(self, mock_investigate):
        mock_investigate.side_effect = [
            self.investigation_result("First correction."),
            self.investigation_result("Revised correction."),
        ]

        self.execute_correction.side_effect = [
            self.failed_execution(),
            self.execute_correction.return_value,
        ]

        result = self.run_test_cycle()

        self.assertEqual(result["status"], "resolved")
        self.assertEqual(len(result["attempts"]), 2)
        self.assertEqual(mock_investigate.call_count, 2)
        self.assertEqual(self.reproduce.call_count, 2)

        feedback = (
            mock_investigate.call_args_list[1]
            .kwargs["feedback"]
        )

        self.assertEqual(len(feedback), 1)

        self.assertEqual(
            feedback[0]["previous_correction"],
            "First correction.",
        )

        self.assertEqual(
            feedback[0]["execution"]["after"],
            "failed",
        )

        self.register_learning.assert_called_once()

    @patch("mindforge.core.run_investigation")
    def test_attempt_limit(self, mock_investigate):
        mock_investigate.side_effect = [
            self.investigation_result("First correction."),
            self.investigation_result("Second correction."),
        ]

        self.execute_correction.return_value = (
            self.failed_execution()
        )

        result = self.run_test_cycle(max_attempts=2)

        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(len(result["attempts"]), 2)
        self.assertEqual(mock_investigate.call_count, 2)
        self.assertEqual(self.execute_correction.call_count, 2)

        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_repeated_correction_blocked(self, mock_investigate):
        mock_investigate.return_value = (
            self.investigation_result("Same correction.")
        )

        self.execute_correction.return_value = (
            self.failed_execution()
        )

        result = self.run_test_cycle()

        self.assertEqual(result["status"], "unresolved")

        self.assertEqual(
            result["attempts"][1]["status"],
            "repeated_correction",
        )

        self.execute_correction.assert_called_once()
        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_no_retry_without_baseline_restoration(
        self, mock_investigate
    ):
        mock_investigate.return_value = (
            self.investigation_result("First correction.")
        )

        self.execute_correction.return_value = (
            self.failed_execution(restored=False)
        )

        result = self.run_test_cycle()

        self.assertEqual(
            result["status"],
            "baseline_not_restored",
        )

        mock_investigate.assert_called_once()
        self.execute_correction.assert_called_once()
        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_evidence_approval_required(self, mock_investigate):
        mock_investigate.return_value = (
            self.investigation_result("Validate input.")
        )

        self.approve_evidence.return_value = False

        result = self.run_test_cycle()

        self.assertEqual(
            result["status"],
            "pending_validation",
        )

        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_regression_failure_prevents_learning(
        self, mock_investigate
    ):
        mock_investigate.return_value = (
            self.investigation_result("Validate input.")
        )

        self.execute_correction.return_value = {
            "status": "completed",
            "after": "passed",
            "regression": "failed",
            "evidence_references": [
                "after-test",
                "failed-regression",
            ],
        }

        result = self.run_test_cycle(max_attempts=1)

        self.assertEqual(result["status"], "unresolved")

        self.assertEqual(
            result["attempts"][0]["validation"]["status"],
            "rejected",
        )

        self.register_learning.assert_not_called()

    @patch("mindforge.core.run_investigation")
    def test_evidence_persisted_before_learning(
        self, mock_investigate
    ):
        mock_investigate.return_value = (
            self.investigation_result("Validate input.")
        )

        result = self.run_test_cycle()

        self.assertEqual(result["status"], "resolved")

        persist_index = self.events.index(
            ("persist", "validated")
        )

        register_index = self.events.index(
            ("register", "validated")
        )

        self.assertLess(persist_index, register_index)

        validated_snapshots = [
            snapshot
            for snapshot in self.snapshots
            if snapshot["status"] == "validated"
        ]

        self.assertTrue(validated_snapshots)

        self.assertEqual(
            validated_snapshots[0]["attempts"][0]
            ["validation"]["status"],
            "validated",
        )

    @patch("mindforge.core.run_investigation")
    def test_investigation_error_stops_cycle(
        self, mock_investigate
    ):
        mock_investigate.side_effect = ConnectionError(
            "Service unavailable."
        )

        result = self.run_test_cycle()

        self.assertEqual(result["status"], "cycle_error")

        self.assertEqual(
            result["error"]["type"],
            "ConnectionError",
        )

        self.execute_correction.assert_not_called()
        self.register_learning.assert_not_called()

        self.assertEqual(
            self.snapshots[-1]["status"],
            "cycle_error",
        )

    def test_invalid_attempt_limit(self):
        for limit in (0, 3, -1, True):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(
                    ValueError,
                    "Invalid attempt limit",
                ):
                    self.run_test_cycle(
                        max_attempts=limit
                    )

        self.reproduce.assert_not_called()
        self.execute_correction.assert_not_called()


if __name__ == "__main__":
    unittest.main()