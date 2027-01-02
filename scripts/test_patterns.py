"""Regression tests for the limited pattern review, including negative controls."""
import unittest

from check_patterns import findings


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

    def test_quote_character_does_not_hide_later_arms(self):
        source = r"""let delimiter = b'"';
Some LIMIT ↦ tt
"Some TEXT ↦ tt"
let escaped = '\"';
Some MAX ↦ tt
"""
        self.assertEqual(list(findings(source)), [(2, 6, "LIMIT"), (5, 6, "MAX")])

    def test_ignores_rust_and_unrelated_names(self):
        self.assertEqual(list(findings("Some(LIMIT) => x\nNotSome MAX ↦ tt")), [])

    def test_multiline(self):
        self.assertEqual(list(findings("Some\n  LIMIT\n  ↦ tt")), [(2, 3, "LIMIT")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
