"""Offline tests for the MindForge AI evidence validator."""

import unittest

from mindforge.validator import validate_evidence


class TestValidator(unittest.TestCase):

    def setUp(self):
        self.valid_input = {
            "before": "failed",
            "after": "passed",
            "regression": "passed",
            "evidence_references": ["evidence/test-results.txt"],
            "human_approved": True,
        }

    def run_validation(self, **overrides):
        data = {**self.valid_input, **overrides}
        return validate_evidence(**data)

    def test_validated_correction(self):
        result = self.run_validation()

        self.assertEqual(result["status"], "validated")
        self.assertEqual(result["validation_method"], "manual_review")
        self.assertTrue(result["human_approved"])

    def test_original_failure_not_reproduced(self):
        result = self.run_validation(before="passed")

        self.assertEqual(result["status"], "rejected")

    def test_correction_failed(self):
        result = self.run_validation(after="failed")

        self.assertEqual(result["status"], "rejected")

    def test_regression_failed(self):
        result = self.run_validation(regression="failed")

        self.assertEqual(result["status"], "rejected")

    def test_pending_execution(self):
        for field in ("before", "after", "regression"):
            with self.subTest(field=field):
                result = self.run_validation(
                    **{field: "not_run"}
                )

                self.assertEqual(
                    result["status"],
                    "pending_validation",
                )

    def test_missing_evidence(self):
        result = self.run_validation(
            evidence_references=[]
        )

        self.assertEqual(result["status"], "pending_validation")

    def test_missing_human_approval(self):
        result = self.run_validation(
            human_approved=False
        )

        self.assertEqual(result["status"], "pending_validation")

    def test_invalid_result(self):
        with self.assertRaisesRegex(ValueError, "Invalid test result"):
            self.run_validation(before="unknown")

    def test_invalid_evidence(self):
        for evidence in ("invalid", [""], [None]):
            with self.subTest(evidence=evidence):
                with self.assertRaises(ValueError):
                    self.run_validation(
                        evidence_references=evidence
                    )

    def test_invalid_human_approval(self):
        with self.assertRaisesRegex(ValueError, "boolean"):
            self.run_validation(human_approved="yes")


if __name__ == "__main__":
    unittest.main()