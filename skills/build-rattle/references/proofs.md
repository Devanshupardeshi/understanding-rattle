# Debug AnTT proofs and loop invariants

When a build reports an open goal, write down the exact claim, the current branch and the facts in scope. Try to produce an input that makes the claim false. This often changes which file you edit.

## Start with the shortest useful check

Run commands from the module root. Use [setup](setup.md) for a nonstandard compiler path.

```bash
bazel run //examples/slots:slots.dev -- --only allocate
bazel run //examples/slots:slots.tests.dev
bazel build //examples/slots:slots
bazel test //examples/slots:slots_test
```

The first two targets give fast feedback for the library and its tests. A final normal build checks the selected target. The test runner executes its cases. Keep the exit status and the first failing goal from each command.

## Choose the file by the missing fact

| Symptom | Check first | Repair |
| --- | --- | --- |
| Subtraction might underflow | Does the current path imply `taken ≤ free`? | Guard the subtraction or fix a swapped operand. Test equal inputs. |
| Caller cannot show the next budget | What does the callee promise? | Prove a suitable postcondition on the callee. Callers cannot rely on its implementation. |
| A counter resets after one loop turn | What facts survive the back edge? | State how the processed prefix relates to the counter. Prove initialization and preservation. |
| Cannot prove a total loop ends | What nonnegative quantity strictly decreases? | Add a measure and account for every branch, including `continue`. |
| AnTT reports `Scope` | Is the operator or constructor imported in this file? | Check the suggested imports, capitalization and native versus unary naturals. |
| A type or field name is missing | Which module and goal names did this revision generate? | Copy the compiler's printed signature. Inspect the goal with a temporary `?`. |
| A tactic hits a resource limit | Is it expanding a large definition or choosing an implicit argument? | Supply the argument or prove a smaller lemma. Record the unresolved goal if it remains. |

## Read a proof file

[The allocation library](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/proofs/Lib.antt) uses the default arithmetic and equality rules together with two facts about list concatenation. They let the queue proof join the completed rows to the mathematical suffix and discard an empty suffix at the end.

```antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

from Rattle.core.specs.Lemmas.Auto use auto
from std.List use append-nil, append_assoc

pub ruleset default_tactic = (auto, append-nil, append_assoc)
```

The tactic tries to construct proof terms for outstanding obligations. AnTT still checks them. For a stubborn goal, ask whether you need arithmetic, a case split or induction. The [official AnTT skill](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/antt/SKILL.md) has examples of `omega` for native arithmetic, `grind` for combinations of facts and `grind_qf` for small case problems. Tactics cannot supply a missing requirement.

An ordinary proof lives in `proofs/Lib.antt`. `proofs/Invariants.antt` supplies loop facts and measures. `specs/Lib.antt` defines the model a client can rely on. The compiler generates records such as `needs` and `given`. Look for their fields in the diagnostic, then compare with the [derivation guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md).

## Work a loop on paper

The [implemented queue](experiments.md) uses an invariant about its remaining suffix. Here is another way to specify the same ordering using prefix sums. Let `C` be initial capacity. Let `D(i)` be the mathematical sum of requests in the first `i` jobs, `G(i)` the sum granted to those jobs and `free` the current remainder. Use mathematical naturals for these sums. The demand of 64 maximum-size requests can exceed a machine `u32`.

**At entry** you have processed zero jobs, emitted an empty list and kept all `C` slots.

**At the loop head** keep these statements together.

1. `0 ≤ i ≤ length jobs` and the output contains exactly `i` rows in input order.
2. `G(i) + free = C`.
3. `G(i) = min(C, D(i))`.
4. For each earlier row, the name and request match the source, and its grant is the difference between the two adjacent capped prefix sums.

**At a step** use `balance` on the old remainder. If demand already reached capacity, the next grant is zero. Otherwise `full` and the two bounds grant just the unfilled part, capped by the request. Append that row and increment `i`. A measure for a `while` loop is `length jobs - i`. The guard must imply that incrementing the index is safe.

**At exit** the guard is false. Together with the index bound this gives `i = length jobs`. The prefix facts now describe the whole plan. The [CLI oracle](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/check_cli.py) implements the capped-prefix calculation. This is an alternative argument. The [checked AnTT invariant](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/proofs/Invariants.antt) uses an ordered list and a recursive model for the suffix. It keeps the same row count and remainder without summing large requests in machine arithmetic.

### Trace a zero-size job

Use the actual [`plan` loop](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt) with capacity `5` and requests `[2, 0, 6]`. Its `rows` vector contains one grant per request, not just grants that consume capacity.

| Point | `now.rows` (emitted grants) | `now.free` (remaining capacity) | `now.want-iterator` (unprocessed requests) |
| --- | --- | ---: | --- |
| Entry | `[]` | 5 | `[2, 0, 6]` |
| After request 2 | `[2]` | 3 | `[0, 6]` |
| After request 0 | `[2, 0]` | 3 | `[6]` |
| After request 6 | `[2, 0, 3]` | 0 | `[]` |

**The zero-size job still advances the loop.** `allocate(3, 0)` returns `(0, 3)`, and the loop calls `rows.push(grant)` even for this zero grant. The free capacity stays at 3 while the emitted row count grows from 1 to 2 and the unprocessed count drops from 2 to 1.

Check the first equality in [`Invariants.antt`](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/proofs/Invariants.antt) just after that step: `now.rows ++ grants now.free now.want-iterator` must equal `grants now.capacity now.requests.now`. Here the former is `[2, 0] ++ grants 3 [6] = [2, 0] ++ [3] = [2, 0, 3]`, the same as `grants 5 [2, 0, 6]`. The other two equalities still hold: the remaining suffix's `leftover 3 [6]` and the whole plan's `leftover 5 [2, 0, 6]` are both 0, and the lengths add to `2 + 1 = 3`.

Use the [recursive definitions of `grants` and `leftover`](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/specs/Lib.antt) to check these values by hand. At exit the suffix is empty, the emitted grants are `[2, 0, 3]`, and the remainder is 0. Skipping `rows.push(0)` would preserve the capacity but break the sequence and row-count equalities.

Read a complete implementation of an invariant in [the reference loop](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#a-loop) and the [halves tests](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/runner/halves).

## Leave a useful failure report

Record the revision, Bazel label, command, first failing clause and a concrete input if known. Separate a false claim from a missing lemma or an unavailable toolchain. Reject a proposed fix that silently narrows legal inputs, erases a postcondition, adds an axiom or skips proofs. If a product decision really changes the contract, review that decision before changing the proof.
