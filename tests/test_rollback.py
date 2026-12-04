"""Regression tests for the shared binary rollback mechanism."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mindforge.rollback import restore_original


class TestRollback(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.authorized_target = "src/comments.py"

        self.target = self.root / self.authorized_target
        self.target.parent.mkdir(parents=True)

        self.original = b"original content\n"
        self.modified = b"modified content\n"

        self.target.write_bytes(self.modified)

    def restore(self, original=None):
        if original is None:
            original = self.original

        return restore_original(
            target=self.target,
            original_source=original,
            repository_root=self.root,
            authorized_target=self.authorized_target,
            original_hash=hashlib.sha256(original).hexdigest(),
        )

    def test_restore_lf(self):
        original = b"line one\nline two\n"

        self.assertTrue(self.restore(original))
        self.assertEqual(self.target.read_bytes(), original)

    def test_restore_crlf(self):
        original = b"line one\r\nline two\r\n"

        self.target.write_bytes(b"line one\nline two\n")

        self.assertTrue(self.restore(original))
        self.assertEqual(self.target.read_bytes(), original)

    def test_already_restored(self):
        self.target.write_bytes(self.original)

        with patch("mindforge.rollback.os.replace") as replace:
            self.assertTrue(self.restore())
            replace.assert_not_called()

    def test_invalid_original_hash(self):
        with self.assertRaises(ValueError):
            restore_original(
                target=self.target,
                original_source=self.original,
                repository_root=self.root,
                authorized_target=self.authorized_target,
                original_hash="invalid",
            )

        self.assertEqual(
            self.target.read_bytes(),
            self.modified,
        )

    def test_unauthorized_target(self):
        other = self.root / "other.py"
        other.write_bytes(self.modified)

        with self.assertRaises(ValueError):
            restore_original(
                target=other,
                original_source=self.original,
                repository_root=self.root,
                authorized_target=self.authorized_target,
                original_hash=hashlib.sha256(
                    self.original
                ).hexdigest(),
            )

        self.assertEqual(other.read_bytes(), self.modified)

    def test_target_outside_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory) / "outside.py"
            outside.write_bytes(self.modified)

            with self.assertRaises(ValueError):
                restore_original(
                    target=outside,
                    original_source=self.original,
                    repository_root=self.root,
                    authorized_target=self.authorized_target,
                    original_hash=hashlib.sha256(
                        self.original
                    ).hexdigest(),
                )

            self.assertEqual(
                outside.read_bytes(),
                self.modified,
            )

    def test_replace_failure_preserves_target(self):
        with patch(
            "mindforge.rollback.os.replace",
            side_effect=OSError("Simulated replacement failure"),
        ):
            with self.assertRaises(OSError):
                self.restore()

        self.assertEqual(
            self.target.read_bytes(),
            self.modified,
        )

        self.assertEqual(
            list(self.target.parent.glob(".mindforge-rollback-*")),
            [],
        )

    def test_temporary_file_removed(self):
        self.assertTrue(self.restore())

        self.assertEqual(
            list(self.target.parent.glob(".mindforge-rollback-*")),
            [],
        )


if __name__ == "__main__":
    unittest.main()