import unittest
from clauses import investigate


class TestClauses(unittest.TestCase):

    # Test 1: there must be exactly 16 rows
    def test_there_are_16_rows(self):
        rows = investigate(1)["results"]
        self.assertEqual(len(rows), 16)

    # Test 2: if a row has no wrong answers, it must have no witness
    def test_rows_with_no_wrong_answer_have_no_witness(self):
        for row in investigate(1)["results"]:
            if row["wrong_pairs"] == 0:
                self.assertIsNone(row["first_wrong_tuple"])

    # Test 3: every witness must be valid
    def test_witness_is_valid(self):
        for row in investigate(1)["results"]:
            if row["wrong_pairs"] == 0:
                continue  

            free, want, grant, left = row["first_wrong_tuple"]
            clauses = row["clauses"]

            # a) all four numbers are 0 or 1
            for number in (free, want, grant, left):
                self.assertIn(number, (0, 1))

            # b) every ON clause is met (our own formulas, no satisfies)
            if "budget" in clauses:
                self.assertTrue(grant <= free)
            if "request" in clauses:
                self.assertTrue(grant <= want)
            if "full" in clauses:
                self.assertTrue(grant == free or grant == want)
            if "balance" in clauses:
                self.assertTrue(grant + left == free)

            # c) the witness is different from the correct answer
            correct_grant = min(free, want)
            correct_left = free - correct_grant
            self.assertNotEqual((grant, left), (correct_grant, correct_left))

    # Test 4: the named case, only "full" switched OFF
    def test_full_off_allows_grant_zero(self):
        rows = investigate(1)["results"]
        row = next(r for r in rows if r["clauses"] == ["budget", "request", "balance"])

        # the witness is free=1, want=1, grant=0, left=1
        self.assertEqual(row["first_wrong_tuple"], [1, 1, 0, 1])

        free, want, grant, left = row["first_wrong_tuple"]
        self.assertTrue(grant <= free)          # budget is met
        self.assertTrue(grant <= want)          # request is met
        self.assertTrue(grant + left == free)   # balance is met
        self.assertFalse(grant == free or grant == want)  # full would catch it


if __name__ == "__main__":
    unittest.main()