---
name: build-rattle
description: Build, test and review software in Anthropic's Rattle language. Use for Rattle .rt programs, AnTT contracts and invariants, Bazel proof failures or the Slotplan example. Excludes the R data-mining GUI.
license: MIT
---

# Build with Rattle

Start with one input that must succeed and a plausible wrong output. Write the property a caller needs to rule out that output. Preserve existing contracts and agreed behavior. For a design or review request, work from the supplied code or a small example without bootstrapping a compiler just to predict a result.

## Check a promise across calls

For a shared budget, specify a property of every prefix of the queue. Suppose `allocate(free, want)` grants `min(free, want)` and returns the grant and unused balance. A faulty caller passes 12 twice. Requests for 7 and 9 then receive 16 in total, even though both individual calls meet their contracts.

Carry the remainder into the next call. This regression test comes from the [Rattle library](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt).

```rattle
#[test]
fn two_requests_share_one_budget() {
    let (first, left) = allocate(12, 7);
    let (second, end) = allocate(left, 9);
    assert!(first == 7 && second == 5 && end == 0);
}
```

For an independent test, sum the requests through each job using mathematical integers. Cap each prefix sum at the original capacity. Subtract the previous capped sum to get that job’s expected grant. This checks order and catches a missing zero row when you compare the full output list. For other stateful code, identify what must pass between calls before choosing the invariant.

## Locate the toolchain

This guide targets [anthropics/rattle at 3237c1496](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). Prefer the project's pinned revision if it differs. Check the nearest `MODULE.bazel`, `BUILD.bazel`, `.bazelrc` and the selected dialect. The upstream compiler path is `rattle/build/rattle` inside the upstream checkout. Bootstrapping can take hours. Check for an existing compatible build first.

Use the language-specific [Rattle instructions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md) and [AnTT instructions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/antt/SKILL.md) at the matching revision for detailed syntax. This research preview is for trusted inputs in isolation. Keep it out of live deployments.

## Build a small end-to-end slice

1. Define units, allowed values, size limits, order, failure behavior and the effects permitted before failure. Use a separate adapter for bytes, files, arguments or network traffic.
2. Express one decision as a plain `.rt` function. Use `requires` only for facts every caller must prove. Check external data in code. Cover all outcomes and changed state with `ensures`. Use `#[total]` for terminating, nonpanicking operations where it fits.
3. Challenge the contract with a constant result, a dropped item or a stale state. If a wrong result still satisfies it, fix the specification before optimizing. Put reusable mathematical definitions in `specs/Lib.antt` and proof choices in `proofs/Lib.antt`.
4. For a loop, relate the emitted prefix plus a model of the remaining work to the intended whole result. Try resetting shared state while keeping each local call valid. See the [caller and queue experiment](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/guide/experiments.md).
5. Implement the smallest complete path including an actual output and an explicit error. The Rust dialect can help with adapters. State what its I/O and panic paths still permit. Avoid assuming a Rust crate or API exists.
6. For an open goal, copy the generated name and facts. Check the failing branch for a counterexample. Supply missing loop facts and a decreasing measure in `proofs/Invariants.antt` or improve a callee's guarantee. Do not quietly strengthen a precondition, weaken a promise, add an axiom or disable a proof to get a pass.

Watch for `Some LIMIT ↦` in AnTT. This can bind a new variable, even if a constant has that name. To require a value, write an explicit equality to the correct generated name. [The source checker](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/check_patterns.py) flags several simple cases and cannot resolve names.

## Verify and report

Replace `//path:name` and the test label with actual targets. From the module root use `bazel run //path:name.dev -- --only function` for fast feedback, `bazel build //path:name` for a verdict and `bazel test //path:name_test` to execute tests. Use the actual proved binary to check bytes, exit codes, limits and failure cases against a separate model.

In the [example project](https://github.com/Devanshupardeshi/understanding-rattle), run `bash scripts/verify.sh`. For a review of a trusted Slotplan commit, use [the fresh check](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/guide/review.md). It intentionally pins this example's graph. For a new product, follow [the architecture exercise](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/guide/architecture.md). For missing tools use [setup](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/guide/setup.md).

Report the exact revision and checks, which functional claims they establish, and the assumptions and unresolved work. Distinguish proved, exercised, inferred and untested behavior. If the compiler is unavailable, give an explicit unverified status and the next command. Never promote a model run or a code-only build to a proof verdict.
