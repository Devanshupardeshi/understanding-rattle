"""Regression tests for the limited pattern review, including negative controls."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check_patterns import findings

SCRIPT = Path(__file__).resolve().parent / "check_patterns.py"


class PatternTests(unittest.TestCase):
    def test_reports_exact_location(self):
        self.assertEqual(list(findings("elim x [\n  Some MAX_SIZE ↦ tt | None ↦ tt ]")),
                         [(2, 8, "MAX_SIZE")])

    def test_ambiguous_numbers(self):
        source = "Some 1u8 ↦ yes\nSome -4 ↦ yes\nSome 12usize ↦ yes"
        self.assertEqual([x[2] for x in findings(source)], ["1u8", "-4", "12usize"])

    def test_distinguishes_equality_and_binders(self):
        source = "result ≡ Some types.LIMIT\nSome amount ↦ amount ≡ types.LIMIT\nSome 2 ↦ tt"
        self.assertEqual(list(findings(source)), [])

    def test_ignores_strings_and_comments(self):
        source = r'''// Some DOC ↦ example
/* Some BAD ↦ /* nested */ after */
"Some TEXT ↦ \" still text"
r##"Some RAW ↦ raw"##
-- Some COMMENT ↦ tt
Some /* intervening comment */ REAL ↦ tt'''
        self.assertEqual([x[2] for x in findings(source)], ["REAL"])

    def test_ignores_rust_and_unrelated_names(self):
        self.assertEqual(list(findings("Some(LIMIT) => x\nNotSome MAX ↦ tt")), [])

    def test_multiline(self):
        self.assertEqual(list(findings("Some\n  LIMIT\n  ↦ tt")), [(2, 3, "LIMIT")])


class PatternCliExitCodeTests(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
        )

    def test_exit_0_on_harmless_rt_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            rt_file = Path(tmp) / "ok.rt"
            rt_file.write_text("Some amount ↦ amount ≡ types.LIMIT\n", encoding="utf-8")
            proc = self._run(str(rt_file))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("Findings: 0.", proc.stdout)

    def test_exit_1_on_suspicious_antt_pattern(self):
        with tempfile.TemporaryDirectory() as tmp:
            antt_file = Path(tmp) / "bad.antt"
            antt_file.write_text("elim x [\n  Some LIMIT ↦ tt | None ↦ tt ]\n", encoding="utf-8")
            proc = self._run(str(antt_file))
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn(str(antt_file), proc.stdout)
            self.assertIn(":2:", proc.stdout)
            self.assertIn("LIMIT", proc.stdout)

    def test_exit_2_on_missing_path_and_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist.antt"
            proc_missing = self._run(str(missing))
            self.assertEqual(proc_missing.returncode, 2)
            self.assertTrue(proc_missing.stderr.strip())
            self.assertIn("does-not-exist.antt", proc_missing.stderr)

            empty_dir = Path(tmp) / "empty"
            empty_dir.mkdir()
            proc_empty = self._run(str(empty_dir))
            self.assertEqual(proc_empty.returncode, 2)
            self.assertTrue(proc_empty.stderr.strip())
            self.assertIn("No .rt or .antt source", proc_empty.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
