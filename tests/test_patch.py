"""Regression tests for deterministic patch generation."""

import unittest

from experiments.execute_mf001 import generate_patch, TARGET_FILE


class TestPatchGeneration(unittest.TestCase):

    def setUp(self):
        self.source = b"def example():\n    return 1\n"
        self.proposal = {
            "target_file": TARGET_FILE,
            "original_code": "    return 1",
            "replacement_code": "    return 2",
        }

    def generate(self, source=None, start=1, end=2):
        return generate_patch(
            proposal=self.proposal,
            original_source=self.source if source is None else source,
            start=start,
            end=end,
        )

    def test_deterministic_generation(self):
        self.assertEqual(self.generate(), self.generate())

    def test_lf_source(self):
        patch = self.generate()
        self.assertIn("-    return 1\n", patch)
        self.assertIn("+    return 2\n", patch)

    def test_crlf_source(self):
        source = self.source.replace(b"\n", b"\r\n")
        patch = self.generate(source=source)
        self.assertIn("-    return 1\r\n", patch)
        self.assertIn("+    return 2\r\n", patch)

    def test_mixed_line_endings(self):
        source = b"def example():\r\n    return 1\n"
        with self.assertRaises(ValueError):
            self.generate(source=source)

    def test_unauthorized_target(self):
        self.proposal["target_file"] = "unauthorized.py"
        with self.assertRaises(ValueError):
            self.generate()

    def test_missing_original(self):
        self.proposal["original_code"] = "    return 99"
        with self.assertRaises(ValueError):
            self.generate()

    def test_ambiguous_original(self):
        source = (
            b"def example():\n"
            b"    return 1\n"
            b"\n"
            b"def another():\n"
            b"    return 1\n"
        )
        with self.assertRaises(ValueError):
            self.generate(source=source, end=5)

    def test_identical_replacement(self):
        self.proposal["replacement_code"] = (
            self.proposal["original_code"]
        )
        with self.assertRaises(ValueError):
            self.generate()

    def test_empty_replacement(self):
        self.proposal["replacement_code"] = ""
        with self.assertRaises(ValueError):
            self.generate()

    def test_empty_original(self):
        self.proposal["original_code"] = ""
        with self.assertRaises(ValueError):
            self.generate()

    def test_invalid_python_syntax(self):
        self.proposal["replacement_code"] = "    return ("
        with self.assertRaises(ValueError):
            self.generate()

    def test_outside_authorized_excerpt(self):
        with self.assertRaises(ValueError):
            self.generate(start=1, end=1)


if __name__ == "__main__":
    unittest.main()
