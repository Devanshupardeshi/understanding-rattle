# Write your first Rattle contract

A worker pool has 12 idle slots. A render asks for 7. An export asks for 9. You have to give each job as much as it can use, in order, without inventing slots.

Start with the smallest useful operation. Given the current budget and one request, return a pair containing the grant and the new budget. A caller can repeat that operation for every job.

## Read the promise before the implementation

```rattle
#[total]
pub fn allocate(free: u32, want: u32) -> (u32, u32)
    ensures budget { result.0 ≤ free }
    ensures request { result.0 ≤ want }
    ensures full { (result.0 ≡ free) ⊎ (result.0 ≡ want) }
    ensures balance { result.0 + result.1 ≡ free }
{
    if want < free {
        (want, free - want)
    } else {
        (free, 0)
    }
}
```

This is the function in [slots/src/lib.rt](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt). Outside the clauses, Rattle works on machine integers. Inside them, AnTT treats each `u32` as a natural number. The plus sign in `balance` therefore means mathematical addition. The subtraction in the body needs its own argument that it fits.

| Clause | Question it answers | Wrong result it catches for `(12, 7)` |
| --- | --- | --- |
| `budget` | Could we give away more than exists? | Granting 13 |
| `request` | Could we give a job more than it asked for? | Granting 12 |
| `full` | Could we always give too little? | Returning `(0, 12)` |
| `balance` | Could the next caller lose a slot? | Returning `(7, 4)` |

`≡` is equality. `⊎` gives two alternatives. The first two clauses put the grant below both inputs. The third forces it to equal one of them. Together they select the smaller input. The fourth fixes the remainder, so every legal input has one permitted pair.

**Why the third clause matters.** A function that always returns `(0, free)` satisfies both upper bounds and conservation. Those three properties permit a scheduler that never runs a job. Try to find that kind of loophole before you write proof code.

## Follow the two branches

When `want < free`, subtraction is safe because the subtrahend is smaller. Taking all of `want` satisfies the right alternative of `full`. Otherwise, including equality, the entire budget fits the request. The left alternative applies and zero remains. The function accepts zeroes and every pair up to `u32::MAX`.

The `#[total]` attribute adds termination and freedom from panic under Rattle's assumptions. A bare `ensures` describes a returning call. Read [the threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) for resource failures.

### Zero, exact, and oversized requests

With `free = 12`, three boundary inputs show how both branches satisfy `full` without needing a special case for equality:

| Request (`want`) | Branch taken | Grant (`result.0`) | Remainder (`result.1`) | Side of `full` that holds |
| ---: | --- | ---: | ---: | --- |
| 0 | `want < free` | 0 | 12 | `result.0 ≡ want` (right) |
| 12 | `else` | 12 | 0 | Both (`result.0 ≡ free` and `result.0 ≡ want`) |
| 13 | `else` | 12 | 0 | `result.0 ≡ free` (left) |

- **Why equality takes the `else` branch:** the condition is strict (`want < free`), so when `want == free` both branches would return `(free, 0)`. Putting equality in `else` avoids an extra branch and keeps `free - want` strictly positive in the `if` branch.
- **Why a zero grant is valid for `want = 0`:** `request` forbids granting more than `0`, so `(0, 12)` is the only legal result. It satisfies `full` through `result.0 ≡ want`, unlike the buggy `(0, free)` body that ignores a positive request.

## Call it twice

| Job | Before | Requested | Granted | After |
| --- | ---: | ---: | ---: | ---: |
| render | 12 | 7 | 7 | 5 |
| export | 5 | 9 | 5 | 0 |
| lint | 0 | 3 | 0 | 0 |

A caller sees the contract. It can reuse `balance` even after the implementation changes. This table checks ordering by hand. The four clauses alone allow callers to reorder jobs. See [how we caught the reset bug](experiments.md) by placing a second contract around the entire queue. The CLI tests still need to check which names end up attached to the rows.

## When should I use requires?

Use a precondition when every legitimate caller can establish it. A helper that subtracts an already approved grant can demand `taken ≤ free`.

```rattle
#[total]
fn debit(free: u32, taken: u32) -> u32
    requires { taken ≤ free }
    ensures { result + taken ≡ free }
{
    free - taken
}
```

That is a refactoring exercise. The caller has to prove the precondition at the call site. Adding `requires { want ≤ free }` to the public allocator would exclude the export in our example. Keep the public operation defined on excess demand. A clause does no input validation at runtime.

## Try to break it

Use the [mutation check](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/challenge.py) after the passing build with `python3 scripts/challenge.py`. It creates temporary copies of the library and changes only the smaller-request branch. In [the Linux run](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50605584522), granting zero triggered `returns-clause-full` and discarding the remainder triggered `returns-clause-balance`. The check rejects an unrelated build failure as evidence.

In a disposable checkout, replace **only** the function body with `{ (0, free) }`. Run `bazel build //examples/slots:slots` with the same build settings as the passing version. Look for a goal about `full`. A download error, a syntax error or a failing test cannot demonstrate that this promise caught the change.

Next, on a clean copy, replace the result in the first arm with `(want, 0)`. Which clause objects to `(12, 7)` now? The answer is `balance`, because seven plus zero cannot account for twelve. Return to the original source and run both the build and tests.

Continue with [Rattle syntax and AnTT](language.md) or the [upstream contract reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#contracts).
