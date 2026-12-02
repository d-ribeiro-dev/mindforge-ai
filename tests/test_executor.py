"""Tests for controlled engineering execution."""

import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from mindforge.executor import (
    ApprovedOperation,
    ControlledExecutor,
)


class TestControlledExecutor(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

        self.operation = ApprovedOperation(
            command=(sys.executable, "--version"),
            working_directory=self.root,
        )

        self.executor = ControlledExecutor(
            self.root,
            {"version": self.operation},
        )

    def test_unauthorized_operation(self):
        result = self.executor.execute(
            "unknown", human_approved=True
        )
        self.assertEqual(result["status"], "blocked")

    def test_missing_human_approval(self):
        result = self.executor.execute("version")
        self.assertEqual(result["status"], "blocked")

    def test_authorized_execution(self):
        result = self.executor.execute(
            "version", human_approved=True
        )
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("Python", result["stdout"])

    def test_timeout(self):
        operation = ApprovedOperation(
            command=(
                sys.executable,
                "-c",
                "import time; time.sleep(5)",
            ),
            working_directory=self.root,
            timeout_seconds=1,
        )

        executor = ControlledExecutor(
            self.root, {"slow": operation}
        )

        result = executor.execute(
            "slow", human_approved=True
        )
        self.assertEqual(result["status"], "timeout")

    def test_outside_allowed_root(self):
        operation = ApprovedOperation(
            command=(sys.executable, "--version"),
            working_directory=self.root.parent,
        )

        with self.assertRaises(ValueError):
            ControlledExecutor(
                self.root, {"outside": operation}
            )

    def test_audit_log(self):
        self.executor.execute("unknown")
        self.executor.execute("version")

        self.assertEqual(len(self.executor.audit_log), 2)

        for entry in self.executor.audit_log:
            self.assertIn("timestamp", entry)
            self.assertEqual(entry["status"], "blocked")

    def test_credentials_not_inherited(self):
        with patch.dict(
            os.environ,
            {"SIE_API_KEY": "dummy-test-key"},
        ):
            environment = self.executor._build_environment()

        self.assertNotIn("SIE_API_KEY", environment)

    def test_invalid_timeout(self):
        operation = ApprovedOperation(
            command=(sys.executable, "--version"),
            working_directory=self.root,
            timeout_seconds=121,
        )

        with self.assertRaises(ValueError):
            ControlledExecutor(
                self.root, {"invalid": operation}
            )

    def test_relative_executable(self):
        operation = ApprovedOperation(
            command=("python", "--version"),
            working_directory=self.root,
        )

        with self.assertRaises(ValueError):
            ControlledExecutor(
                self.root, {"relative": operation}
            )


if __name__ == "__main__":
    unittest.main()