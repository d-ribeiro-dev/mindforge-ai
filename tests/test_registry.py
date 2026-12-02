"""Offline tests for the MindForge AI knowledge registry."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mindforge.registry import register_knowledge, record_reuse
from mindforge.memory import load_knowledge
from mindforge.validator import validate_evidence


class TestRegistry(unittest.TestCase):

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(self.directory.name) / "knowledge.json"

        self.existing_record = {
            "id": "MF-001",
            "status": "approved",
            "evidence_level": "runtime_verified",
        }

        self.path.write_text(
            json.dumps([self.existing_record]),
            encoding="utf-8",
        )

        self.record = {
            "id": "MF-TEST",
            "context": {
                "project": "Synthetic test",
                "component": "process.py",
                "function": "process",
            },
            "symptoms": ["Unexpected return value."],
            "root_cause": "Incorrect early return.",
            "solution": "Preserve original input.",
            "failure_pattern": "Input-output contract violation.",
            "applicability": ["Early termination"],
            "regression_tests": [],
            "lessons": ["Preserve the external contract."],
            "known_limitations": ["Synthetic test record."],
            "related_cases": [],
            "tags": ["early-return"],
            "provenance": {
                "origin": "Synthetic unit test"
            },
            "created_at": "2026-12-01",
        }

        self.validation = validate_evidence(
            before="failed",
            after="passed",
            regression="passed",
            evidence_references=["synthetic-evidence.txt"],
            human_approved=True,
        )

    def register(self):
        return register_knowledge(
            record=self.record,
            validation=self.validation,
            path=self.path,
        )

    def test_register_valid_knowledge(self):
        result = self.register()

        self.assertEqual(result["status"], "registered")
        self.assertEqual(result["record_id"], "MF-TEST")
        self.assertEqual(result["total_records"], 2)

        records = load_knowledge(self.path)
        new_record = records[-1]

        self.assertEqual(new_record["status"], "approved")
        self.assertEqual(
            new_record["evidence_level"],
            "runtime_verified",
        )
        self.assertEqual(
            new_record["validation"],
            self.validation,
        )

    def test_preserve_existing_records(self):
        self.register()

        records = load_knowledge(self.path)

        self.assertEqual(records[0], self.existing_record)
        self.assertEqual(len(records), 2)

    def test_duplicate_record(self):
        self.record["id"] = "MF-001"

        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.register()

        self.assertEqual(len(load_knowledge(self.path)), 1)

    def test_unvalidated_knowledge(self):
        self.validation["status"] = "pending_validation"

        with self.assertRaisesRegex(ValueError, "validated"):
            self.register()

    def test_missing_human_approval(self):
        self.validation["human_approved"] = False

        with self.assertRaisesRegex(ValueError, "approval"):
            self.register()

    def test_invalid_validation_results(self):
        self.validation["results"]["after"] = "failed"

        with self.assertRaisesRegex(ValueError, "validation results"):
            self.register()

    def test_missing_evidence(self):
        self.validation["evidence_references"] = []

        with self.assertRaisesRegex(ValueError, "evidence"):
            self.register()

    def test_invalid_record(self):
        del self.record["root_cause"]

        with self.assertRaisesRegex(ValueError, "root_cause"):
            self.register()

    @patch(
        "mindforge.registry.os.replace",
        side_effect=OSError("Simulated write failure"),
    )
    def test_preserve_memory_on_write_failure(self, mock_replace):
        original_content = self.path.read_bytes()

        with self.assertRaises(OSError):
            self.register()

        self.assertEqual(
            self.path.read_bytes(),
            original_content,
        )

        self.assertEqual(
            list(self.path.parent.glob("*.tmp")),
            [],
        )

    def test_record_valid_reuse(self):
        self.register()

        original_records = load_knowledge(self.path)

        result = record_reuse(
            record_id="MF-TEST",
            case_id="MF-TEST-REUSE",
            validation=self.validation,
            path=self.path,
        )

        records = load_knowledge(self.path)

        self.assertEqual(result["status"], "reuse_recorded")
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0], original_records[0])

        updated_record = records[1]

        self.assertEqual(len(updated_record["reuse_history"]), 1)

        self.assertEqual(
            updated_record["reuse_history"][0]["case_id"],
            "MF-TEST-REUSE",
        )

        self.assertEqual(
            updated_record["reuse_history"][0]["validation"],
            self.validation,
        )

        for field, value in original_records[1].items():
            if field != "reuse_history":
                self.assertEqual(updated_record[field], value)

    def test_duplicate_reuse(self):
        self.register()

        record_reuse(
            record_id="MF-TEST",
            case_id="MF-REUSE",
            validation=self.validation,
            path=self.path,
        )

        original_content = self.path.read_bytes()

        with self.assertRaisesRegex(ValueError, "Duplicate"):
            record_reuse(
                record_id="MF-TEST",
                case_id="MF-REUSE",
                validation=self.validation,
                path=self.path,
            )

        self.assertEqual(
            self.path.read_bytes(),
            original_content,
        )

    def test_reuse_without_human_approval(self):
        self.register()
        original_content = self.path.read_bytes()

        self.validation["human_approved"] = False

        with self.assertRaisesRegex(ValueError, "approval"):
            record_reuse(
                record_id="MF-TEST",
                case_id="MF-REUSE",
                validation=self.validation,
                path=self.path,
            )

        self.assertEqual(
            self.path.read_bytes(),
            original_content,
        )

    def test_reuse_unvalidated_evidence(self):
        self.register()
        original_content = self.path.read_bytes()

        self.validation["status"] = "pending_validation"

        with self.assertRaisesRegex(ValueError, "validated"):
            record_reuse(
                record_id="MF-TEST",
                case_id="MF-REUSE",
                validation=self.validation,
                path=self.path,
            )

        self.assertEqual(
            self.path.read_bytes(),
            original_content,
        )

    def test_reuse_unknown_record(self):
        original_content = self.path.read_bytes()

        with self.assertRaisesRegex(ValueError, "not found"):
            record_reuse(
                record_id="MF-UNKNOWN",
                case_id="MF-REUSE",
                validation=self.validation,
                path=self.path,
            )

        self.assertEqual(
            self.path.read_bytes(),
            original_content,
        )

    def test_reuse_write_failure(self):
        self.register()
        original_content = self.path.read_bytes()

        with patch(
            "mindforge.registry.os.replace",
            side_effect=OSError("Simulated write failure"),
        ):
            with self.assertRaises(OSError):
                record_reuse(
                    record_id="MF-TEST",
                    case_id="MF-REUSE",
                    validation=self.validation,
                    path=self.path,
                )

        self.assertEqual(
            self.path.read_bytes(),
            original_content,
        )

        self.assertEqual(
            list(self.path.parent.glob("*.tmp")),
            [],
        )


if __name__ == "__main__":
    unittest.main()