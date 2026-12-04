"""Git integration tests for MindForge binary rollback."""

import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from mindforge.rollback import restore_original


class TestRollbackIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.authorized_target = "src/comments.py"

        self.target = self.root / self.authorized_target
        self.target.parent.mkdir(parents=True)

        self.git("init")
        self.git("config", "--local", "core.autocrlf", "true")
        self.git("config", "--local", "user.name", "MindForge Test")
        self.git(
            "config",
            "--local",
            "user.email",
            "test@example.invalid",
        )

        self.original = b"line one\r\nline two\r\n"
        self.target.write_bytes(self.original)

        self.git("add", "--", self.authorized_target)
        self.git(
            "-c",
            "commit.gpgsign=false",
            "-c",
            "core.hooksPath=" + str(self.root / "no-hooks"),
            "commit",
            "-m",
            "Initial test baseline",
        )

        self.original_commit = self.git("rev-parse", "HEAD")

        self.original_hash = hashlib.sha256(
            self.target.read_bytes()
        ).hexdigest()

        self.assertEqual(self.target.read_bytes(), self.original)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def git(self, *args):
        environment = {
            key: value
            for key, value in os.environ.items()
            if key.upper() in {
                "SYSTEMROOT",
                "PATH",
                "TEMP",
                "TMP",
            }
        }

        environment["GIT_TERMINAL_PROMPT"] = "0"
        environment["GIT_CONFIG_NOSYSTEM"] = "1"
        environment["GIT_CONFIG_GLOBAL"] = os.devnull

        result = subprocess.run(
            [
                "git",
                "-c",
                "core.hooksPath=" + os.devnull,
                *args,
            ],
            cwd=self.root,
            capture_output=True,
            text=True,
            shell=False,
            check=True,
            timeout=30,
            env=environment,
        )

        return result.stdout.strip()

    def restore(self):
        return restore_original(
            target=self.target,
            original_source=self.original,
            repository_root=self.root,
            authorized_target=self.authorized_target,
            original_hash=self.original_hash,
        )

    def assert_baseline_restored(self):
        self.assertEqual(
            self.target.read_bytes(),
            self.original,
        )

        self.assertEqual(
            hashlib.sha256(
                self.target.read_bytes()
            ).hexdigest(),
            self.original_hash,
        )

        self.assertEqual(
            self.git("status", "--porcelain"),
            "",
        )

        self.assertEqual(
            self.git("rev-parse", "HEAD"),
            self.original_commit,
        )

    def test_restore_after_failed_correction(self):
        self.target.write_bytes(b"incorrect correction\n")

        self.assertNotEqual(
            self.git("status", "--porcelain"),
            "",
        )

        self.assertTrue(self.restore())
        self.assert_baseline_restored()

    def test_restore_after_line_ending_conversion(self):
        self.target.write_bytes(
            self.original.replace(b"\r\n", b"\n")
        )

        self.assertNotEqual(
            hashlib.sha256(
                self.target.read_bytes()
            ).hexdigest(),
            self.original_hash,
        )

        self.assertTrue(self.restore())
        self.assert_baseline_restored()

    def test_isolated_git_line_ending_configuration(self):
        index_hash = self.git(
            "rev-parse",
            ":" + self.authorized_target,
        )

        self.git("config", "--local", "core.autocrlf", "false")

        unnormalized_hash = self.git(
            "hash-object",
            self.authorized_target,
        )

        self.assertNotEqual(unnormalized_hash, index_hash)

        self.git("config", "--local", "core.autocrlf", "true")

        normalized_hash = self.git(
            "hash-object",
            self.authorized_target,
        )

        self.assertEqual(normalized_hash, index_hash)
        self.assert_baseline_restored()


if __name__ == "__main__":
    unittest.main()