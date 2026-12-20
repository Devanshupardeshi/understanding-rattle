"""Enumerate the implications of the four single-request clauses.

Only tuples with nonnegative integer components in range(BOUND + 1) are
enumerated. This is a finite experiment, separate from the AnTT proof.
"""
from itertools import product
import json

BOUND = 8
LABELS = ("budget", "request", "full", "balance")


def satisfies(free, want, grant, left):
    return (grant <= free, grant <= want, grant in (free, want), grant + left == free)


def investigate(bound=BOUND):
    if not 1 <= bound <= 32:
        raise ValueError("Use a bound between 1 and 32")
    rows = []
    for mask in range(16):
        indices = [i for i in range(4) if mask & (1 << i)]
        rows.append({"clauses": [LABELS[i] for i in indices], "wrong_pairs": 0,
                     "ambiguous_inputs": 0, "first_wrong_tuple": None})
    values = range(bound + 1)
    for free, want in product(values, repeat=2):
        correct = min(free, want)
        seen = set()
        for grant, left in product(values, repeat=2):
            if (grant, left) == (correct, free - correct):
                if not all(satisfies(free, want, grant, left)):
                    raise AssertionError("Model rejects the answer")
                continue
            facts = satisfies(free, want, grant, left)
            passing = sum(1 << i for i, holds in enumerate(facts) if holds)
            # Visit every subset of the clauses this particular wrong answer meets.
            mask = passing
            while True:
                row = rows[mask]
                row["wrong_pairs"] += 1
                if mask not in seen:
                    row["ambiguous_inputs"] += 1
                    seen.add(mask)
                if row["first_wrong_tuple"] is None:
                    row["first_wrong_tuple"] = [free, want, grant, left]
                if mask == 0:
                    break
                mask = (mask - 1) & passing
    exact = [row["clauses"] for row in rows if not row["wrong_pairs"]]
    if exact != [["request", "full", "balance"], list(LABELS)]:
        raise AssertionError(exact)
    return {"bound": bound, "inputs": len(values)**2, "tuples": len(values)**4,
            "tuple_order": ["free", "want", "grant", "left"], "results": rows}


if __name__ == "__main__":
    print(json.dumps(investigate(), indent=2))
