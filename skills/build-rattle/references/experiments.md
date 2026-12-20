# How a proved caller spent 16 of 12 slots

**We built a Rattle program that grants seven slots to the first job and nine to the second, even though the pool holds twelve.** Its ordinary proved build passed. We then put the same mistake inside a loop with a contract for the whole queue. AnTT rejected the change.

These are experiments from Understanding Rattle. You can inspect the [exact source revision](https://github.com/Devanshupardeshi/understanding-rattle/tree/768443725bc5ec532f8ea4ca27f543e1736ce108) and [Linux run](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50607661209). The result concerns the promises we wrote. It provides no evidence that AnTT accepted a false theorem.

## Experiment 1. Which clause changes the answer?

Our function returns a grant `g` and a remainder `r`. The inputs are the budget `f` and the request `w`. Imagine an implementer looking for the cheapest way to satisfy your contract. Could it produce a wrong pair?

The [enumerator](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/labs/clauses.py) tries every value from 0 through 8 for all four quantities. That gives 81 input pairs and 81 candidate return pairs per input. For each of the 6,561 tuples, it checks which subsets of the four clauses accept it. An answer is wrong if it differs from `(min(f,w), f - min(f,w))`.

| Clause removed | Inputs allowing a wrong answer, out of 81 | Wrong tuples | First example as inputs → output |
| --- | ---: | ---: | --- |
| None | 0 | 0 | None |
| `budget` | 0 | 0 | None |
| `request` | 36 | 36 | `(1, 0) → (1, 0)` |
| `full` | 64 | 204 | `(1, 1) → (0, 1)` |
| `balance` | 81 | 648 | `(0, 0) → (0, 1)` |

The two count columns answer different questions. With no `balance`, all 81 inputs have a unique correct grant but eight wrong choices of remainder. This gives 648 wrong tuples. These counts describe the chosen finite domain. They are neither probabilities nor estimates of real failure rates.

## Why one clause is redundant

The fourth clause says `g + r = f` over natural numbers. Because `r ≥ 0`, it follows that `g ≤ f`. The explicit budget bound is useful documentation, but removing it leaves the same allowed results. This reasoning holds at the full `u32` range because the contract uses mathematical addition.

Now combine that derived bound with `g ≤ w` and the requirement that `g` equal one of the two inputs. Only `min(f,w)` remains. Conservation fixes the remainder. Of the 16 possible subsets, exactly two specify the intended pair, with and without the explicit budget bound. Each of the other three clauses has a counterexample in the table even if every other clause stays.

We also checked the implication in Rattle. [The temporary caller](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/labs/queue.py) omits the explicit budget clause in a copy of the library. It then asks a new total function to prove that the grant fits the original capacity. That build passed. The real library retains all four clauses for readers.

**Transfer the method.** For any proposed contract, try removing one fact in a disposable copy. Write a caller that still needs the missing fact. If it can prove the fact, find the implication. If it cannot, look for a concrete counterexample before blaming the prover.

## Experiment 2. Individually valid calls can overbook a queue

The deliberately wrong client makes two valid calls.

```rattle
let (first, _) = allocate(12, 7);
let (second, _) = allocate(12, 9);
```

Each request sees twelve slots. The second call forgets the five left by the first. The executable printed `7 9`. Its two grants sum to sixteen. The binary makes no functional promise connecting the calls, so every local promise can still be true.

| State sent to job two | First grant | Second grant | Remainder reported after job two | Grants plus remainder |
| --- | ---: | ---: | ---: | ---: |
| Correct remainder of 5 | 7 | 5 | 0 | 12 |
| Reset capacity of 12 | 7 | 9 | 3 | 19 |

An end-of-run check for a negative remainder would miss this bug. Every value here is nonnegative. To catch it, compare the whole result with the initial demand and capacity.

## Experiment 3. Move the promise to the queue

The [new function](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt) accepts a capacity and a slice of requests. Its three clauses say which ordered list to return, how much remains, and how many rows there are.

```rattle
#[total]
pub fn plan(capacity: u32, requests: &[u32]) -> (Vec<u32>, u32)
    ensures sequence { result.0 ≡ specs.grants capacity requests.now }
    ensures residual { result.1 ≡ specs.leftover capacity requests.now }
    ensures count { length result.0 ≡ length requests.now }
{
    let mut rows = Vec::new();
    let mut free = capacity;
    for &want in requests {
        let (grant, left) = allocate(free, want);
        rows.push(grant);
        free = left;
    }
    (rows, free)
}
```

The [AnTT model](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/specs/Lib.antt) uses a different expression from the branch in `allocate`. In the natural numbers the new budget is `free - want` with a floor of zero. The grant is the difference between the old and new budgets. Ordinary unsigned subtraction in the executable still needs a proof against underflow.

Our [loop invariant](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/proofs/Invariants.antt) relates the completed prefix to the unfinished suffix. Take the rows already produced. Append the mathematical grants for every remaining request, starting at the current budget. The combined list must equal the model of the original queue. The invariant also keeps the final remainder and the row count consistent.

| Completed jobs | Concrete prefix | Free | Model of the remaining grants | Combined outputs |
| --- | --- | ---: | --- | --- |
| None | `[]` | 12 | `[7, 5, 0]` | `[7, 5, 0]` |
| render | `[7]` | 5 | `[5, 0]` | `[7, 5, 0]` |
| render, export | `[7, 5]` | 0 | `[0]` | `[7, 5, 0]` |
| All | `[7, 5, 0]` | 0 | `[]` | `[7, 5, 0]` |

The experiment first builds a clean copy, then changes exactly one argument from `allocate(free, want)` to `allocate(capacity, want)`. The compiler reported `loop-want-preserved`. After a reset, it cannot show that the new prefix and remaining suffix still describe the same queue.

The model says nothing about job names, the text parser or the output bytes. The CLI tests check those separately. Their oracle uses capped prefix sums with Python integers, giving us another way to notice a mismatch.

## Test the handoff

This [regression test](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt) passes the remaining balance to the next call. Resetting it to 12 would change the second grant from 5 to 9.

```rattle
#[test]
fn two_requests_share_one_budget() {
    let (first, left) = allocate(12, 7);
    let (second, end) = allocate(left, 9);
    assert!(first == 7 && second == 5 && end == 0);
}
```

To calculate expected results independently, sum demand through each job and cap that sum at the original capacity. Subtract the previous capped sum to obtain the current grant. Compare every row and the final balance. A total would miss a dropped zero row.

## Reproduce the evidence

Run the first command with standard Python 3.10+ on any platform. The other commands need the [Linux setup](setup.md). The experiments create and remove temporary packages, leaving the application's source untouched.

```bash
python3 labs/clauses.py
bash scripts/verify.sh
python3 scripts/challenge.py
python3 labs/queue.py
```

Look for a proved budget bound, a wrong caller that prints seven and nine, and a rejected queue edit with a loop goal. [Read all sixteen rows](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/labs/results.json) or read [the comparison script](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/labs/queue.py). A compile error unrelated to the invariant would be inconclusive.

## Apply it to a different product

Suppose an upload tool splits a file into chunks. A check that each chunk fits the size limit still permits duplicate chunks and gaps. Give the whole operation a second promise. Concatenating its ordered chunks must recover the original bytes. Then try resetting the offset on every iteration. Decide in advance which loop fact should fail. This is an exercise for a new product.
