# Build a complete Rattle command-line app

**Slotplan** turns a capacity and an ordered list of jobs into a single JSON allocation plan. It works offline. It answers a planning question and never reserves a real worker. Repeating the same arguments produces the same plan.

## Run it

After [setup](setup.md), run from the project root.

```bash
bazel run //examples/slotplan:slotplan -- 12 render=7 export=9 lint=3
```

The program writes one compact line. Here is the same JSON with indentation.

```json
{
  "capacity": 12,
  "jobs": [
    {"name":"render","requested":7,"granted":7},
    {"name":"export","requested":9,"granted":5},
    {"name":"lint","requested":3,"granted":0}
  ],
  "remaining": 0
}
```

Swapping the first two jobs gives export 9 and render 3. A change in order is a product decision. Total demand and capacity alone cannot tell you who gets the slots.

## Reject a duplicate job name

The following is expected behavior from reading the source (the executable was not run for this example).

```bash
bazel run //examples/slotplan:slotplan -- 12 render=7 render=9
```

The Slotplan process exits with status 2, leaves stdout empty and writes the following to stderr (Bazel itself may also print messages):

```text
slotplan: duplicate job name
Usage: slotplan CAPACITY NAME=COUNT [NAME=COUNT ...]
Example: slotplan 12 render=7 export=9 lint=3
```

In [input.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/input.rt), the parser already has a valid first request in its local list when it compares the next name against previous names. It returns an error for the second `render`. In [main.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/main.rt), the error branch calls `invalid` rather than generating or writing a report, so even the valid first request cannot appear as a partial plan.

Use a distinct name for the second job:

```bash
bazel run //examples/slotplan:slotplan -- 12 render=7 export=9
```

Expected result: status 0 and one JSON plan on stdout, with grants of 7 and 5 respectively and 0 remaining slots.

## Follow a request through the source

| Step | File | Responsibility |
| --- | --- | --- |
| 1 | [main.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/main.rt) | Decode UTF-8 arguments, recognize `--help` and translate failures into exit codes. |
| 2 | [input.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/input.rt) | Parse all fields, enforce limits and reject duplicate names before output. |
| 3 | [report.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/report.rt) | Collect requests in input order, call `plan` once and render the returned rows alongside job names. |
| 4 | [lib.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt) | Check the whole queue against [the AnTT model](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/specs/Lib.antt), with `allocate` for each step. |
| 5 | [main.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/main.rt) | Write and flush the report. Return a distinct status on a detected write failure. |

Open the [binary's BUILD file](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/BUILD.bazel) to see the relationship. `//examples/slots:slots` is a separate Rattle library. It depends only on the standard library. The CLI uses Rattle's Rust dialect for its adapters and calls the plain Rattle library.

## Define the interface

- **Input** accepts a capacity and 1–64 jobs of the form `NAME=COUNT`. Counts use 1–10 ASCII decimal digits from 0 through 4294967295, including zero-padded values.
- **Names** are case-sensitive, unique and 1–32 ASCII letters, digits, hyphens or underscores. This also keeps JSON escaping simple. If you widen the alphabet, use a proper encoder before shipping that change.
- **Success** returns 0 with newline-terminated JSON on stdout. The special invocation `--help` returns 0 with usage text.
- **Bad input** returns 2, emits a diagnostic to stderr and writes no plan. One malformed job invalidates the whole request.
- **Detected output failure** returns 3. A partial write is possible. Consumers must check the exit status before acting on output.

The parser collects OS arguments before validating job count. The 64-job rule bounds accepted plans. It is no protection against unlimited input in a future server. Limit bytes before decoding at a network boundary.

## Test the whole process

```bash
bash scripts/verify.sh
```

The [verification script](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/verify.sh) builds both targets with proof checks, runs both native test suites and invokes [an independent Python oracle](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/check_cli.py) on the resulting Linux executable. It prints the executable's SHA-256 so a review can identify the tested bytes.

The oracle counts total demand seen so far using arbitrary-precision integers. It caps the total before and after a request and takes the difference. This catches a CLI that accidentally passes the original budget to every call, even when `allocate` itself is correct. Generated cases use a fixed seed. A failing write is exercised with Linux `/dev/full`.

## What has a contract?

The library specifies a single step with `allocate` and a complete ordered sequence of grants with `plan`. Its [invariant](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/proofs/Invariants.antt) keeps the computed prefix and remaining work consistent with the original queue. [The reset experiment](experiments.md) demonstrates the difference this makes.

The CLI constructs a vector of request counts and later attaches names to grants. A bug in either adapter could still reorder rows or attach the wrong name. The parser, JSON format, diagnostic text, exit status and actual I/O remain outside the queue theorem. The independent process tests cover concrete examples of each.

To check a committed version with fresh build outputs, follow [the review workflow](review.md).
