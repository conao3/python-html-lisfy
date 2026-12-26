import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def run_cli(*args, stdin=""):
    return subprocess.run(
        [sys.executable, "-m", "html_lisfy", *args],
        input=stdin,
        capture_output=True,
        encoding="utf-8",
        check=False,
        timeout=10,
    )


class CliTests(unittest.TestCase):
    def test_repl_recovers_after_malformed_line(self):
        result = run_cli(stdin="<p>\n<p>OK</p>\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("html-lisfy> ", result.stdout)
        self.assertIn("(p nil OK)\n", result.stdout)
        self.assertIn("missing closing tag </p>", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_batch_stdin_does_not_print_prompts(self):
        result = run_cli("-", stdin="<p>one</p>\n<p>two</p>")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "(p nil one)\n(p nil two)\n")
        self.assertEqual(result.stderr, "")

    def test_batch_file_handles_utf8_bom(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test file.html"
            path.write_text("<p>こんにちは</p>", encoding="utf-8-sig")
            result = run_cli(str(path))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "(p nil こんにちは)\n")
        self.assertEqual(result.stderr, "")

    def test_invalid_batch_has_nonzero_status_and_no_partial_stdout(self):
        result = run_cli("-", stdin="<p>OK</p>\n<div></p>")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Expected closing tag </div>", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_batch_rejects_detached_tag_name_without_partial_stdout(self):
        result = run_cli("-", stdin="<ok/>< p/>")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Expected element name", result.stderr)

    def test_missing_or_invalid_utf8_file_reports_clean_error(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.html"
            bad = Path(directory) / "bad.html"
            bad.write_bytes(b"\xff")
            for path in (missing, bad):
                with self.subTest(path=path):
                    result = run_cli(str(path))
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("html-lisfy:", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)

    def test_help_and_unknown_arguments(self):
        result = run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage: html-lisfy", result.stdout)
        self.assertIn("standard input", result.stdout)
        self.assertEqual(run_cli("--unknown").returncode, 2)
