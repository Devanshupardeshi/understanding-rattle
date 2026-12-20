"""Run end-to-end checks against a built x86-64 Linux slotplan executable."""
import json
import random
import subprocess
import sys
from pathlib import Path


def run(args, status=0, stdout=subprocess.PIPE):
    result = subprocess.run([binary, *args], stdout=stdout, stderr=subprocess.PIPE, timeout=5)
    if result.returncode != status:
        raise AssertionError((args, status, result.returncode, result.stderr))
    if status and (not result.stderr or result.stdout):
        raise AssertionError(("expected a diagnostic only", args, result))
    if not status and result.stderr:
        raise AssertionError(("unexpected stderr", args, result.stderr))
    return result.stdout


def expected(capacity, requests):
    # Independent oracle. Each grant is the change in capped prefix demand.
    total = 0
    jobs = []
    for name, count in requests:
        before = min(total, capacity)
        total += count
        grant = min(total, capacity) - before
        jobs.append(dict(name=name, requested=count, granted=grant))
    return dict(capacity=capacity, jobs=jobs, remaining=max(0, capacity - total))


def check(capacity, requests):
    args = [str(capacity)] + [f"{name}={n}" for name, n in requests]
    data = run(args)
    oracle = expected(capacity, requests)
    canonical = (json.dumps(oracle, separators=(",", ":")) + "\n").encode()
    if data != canonical:
        raise AssertionError((args, canonical, data))


def suite():
    if not run(["--help"]).startswith(b"Usage: slotplan "):
        raise AssertionError("bad help")
    limit = 2**32 - 1
    check(12, [("render", 7), ("export", 9), ("lint", 3)])
    check(0, [("a", 0), ("a_b-1", limit)])
    check(limit, [("x" * 32, limit), ("y", limit)])
    check(9, [("A", 5), ("a", 0)])
    check(limit, [(f"j{i}", limit) for i in range(64)])
    if json.loads(run(["0010", "task=0004"]))["remaining"] != 6:
        raise AssertionError("decimal input changed")
    rng = random.Random(612)
    for i in range(80):
        bound = 16 if i % 2 else 2**32
        jobs = [(f"stage-{n}", rng.randrange(bound)) for n in range(rng.randint(1, 64))]
        check(rng.randrange(bound), jobs)
    for bad in [[], ["3"], ["-1", "x=0"], ["+1", "x=1"], ["4294967296", "x=0"],
                ["2", "x=1", "x=0"], ["2", *[f"x{i}=0" for i in range(65)]],
                [b"2", b"x=\xff"]]:
        run(bad, 2)
    for tail in ["x", "=1", "x=", "x=1=2", "x=-1", "x=+2", "x=4294967296", "x=00000000000",
                 "x= 1", "x y=1", 'x"=1', "x\\=1", "x\n=1", "é=1", "x" * 33 + "=1"]:
        run(["10", "ok=2", tail], 2)
    with open("/dev/full", "wb") as full:
        run(["1", "x=1"], 3, stdout=full)
    print("Passed 85 plans, decimal padding, help, 23 invalid inputs and a failed write.")


if __name__ == "__main__":
    binary = Path(sys.argv[1]).resolve(strict=True)
    suite()
