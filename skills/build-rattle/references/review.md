# Check a Rattle build from a fresh commit

A fast build helps during an edit. For a review, we also want to know exactly which inputs were checked and whether the result used earlier proof outputs. Slotplan now has a separate [fresh review workflow](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/.github/workflows/review.yml) for that question.

Use only trusted sources in a trusted environment. This workflow makes several accidental mistakes easier to detect. It does not isolate hostile source code, make the proof checker sound or authorize deployment.

## What this repository can check

| Concern in Anthropic's threat model | What we changed | Remaining assumption |
| --- | --- | --- |
| Stale proof outputs | The review job restores no cross-run proof cache. Each run gets a new Bazel output base and an empty AnTT cache directory. Prechecked library mode is off. | Rattle can share intermediate results within one build. Its implementation and file handling remain trusted. |
| Edits while building | Build a snapshot from one Git commit. Compare the reviewed source hashes before and after. | The check cannot rule out a hostile process changing bytes briefly and restoring them. |
| A build skips or weakens verification | Pin the reviewed Bazel rules for this example by digest. Ignore user rc files. Require a configured `RattleVerdict` action, a successful normal build and a single expected executable. | A configured action alone is insufficient. Bazel, the rules, dependencies and compiler still have to behave correctly. |
| Added axioms and foreign code | Review changes to the exact build graph. Reject unexpected verdict arguments and additional outputs such as an axiom listing. | This checks a specific graph. The logic and built-in definitions still require trust. |
| Library-only evidence | Build the complete CLI with the library, rerun native tests and check the exact executable against the independent model. | The parser, job names, serialization and I/O have no end-to-end functional theorem. |
| A correct function used incorrectly | Give the entire ordered queue a contract. [Introduce a reset in a copy](experiments.md) and require the invariant to catch it. | The queue model must express the desired product policy. |

## Find misleading patterns before a build

Suppose a function may return a capacity and you want it to return the configured limit. The pattern `Some LIMIT ↦ ...` looks like a comparison. In an AnTT arm the name can introduce a new variable. A value of 11 can match even when the configuration says 12. Anthropic documents this in [contracts that mislead](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL_DETAILS.md#contracts-that-mislead).

For a result that must equal a crate-root constant, require `result ≡ Some types.LIMIT`. If absence is allowed, handle `None` separately, give the payload a fresh lowercase name and compare that value explicitly. Check the path of the constant in the generated namespace.

Our [pattern checker](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/check_patterns.py) reads files or directories without executing the target. Run it on the source tree you want to review.

```bash
python3 scripts/check_patterns.py examples
python3 scripts/test_patterns.py
```

It reports file, line and column for simple `Some NAME ↦`, `Some -1 ↦` and `Some 1u8 ↦` shapes. Exit 0 means it found none of these shapes, 1 means review a match and 2 means the input could not be checked.

This is a narrow lexical check for `.rt` and `.antt`. It skips common comments and strings. It can flag intentional uppercase binders or constructors. It cannot resolve names, expand macros, distinguish all literal and comment forms or handle nested patterns reliably. Review the clause and test a wrong value even when this check is quiet.

## Run the checks

On a trusted checkout with a Python 3.10+ interpreter, the first command exercises the review code without compiling Rattle. The second needs [the pinned Linux tools](setup.md).

```bash
python3 scripts/test_review.py
python3 scripts/review.py
```

The script expects an unchanged committed example. It reads `RATTLE_WORKSPACE` or the default sibling `../rattle/rattle`. It compares the upstream revision and compiler hash with the reviewed values. A different compiler is a different experiment. Investigate a mismatch before changing the expected hash.

The final JSON includes the Git revision, compiler digest, source digests, selected binary target, executable digest and test statuses. In GitHub Actions it also appears in the job summary. The review checks an ephemeral binary and discards the temporary directory. It never replaces your local build or publishes an executable.

## Did cached and fresh builds agree?

For [commit 19a549c](https://github.com/Devanshupardeshi/understanding-rattle/tree/19a549c8fe2ea6d3790b026891a774415d760799) we compared two hosted Linux runs. The [regular workflow](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50608016991) allowed reuse of cached proof outputs. The [fresh review](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50608017028) built the committed application in an empty output base. Both ran the executable against the same test oracle. Both reported the same SHA-256 digest for Slotplan.

```text
55575fd6b82c24f2f6be4fa6bb41519bf775cb83c4a71a13b5b19f7a4b51437e
```

This is a result for one source revision, toolchain and pair of builds. Both runs rely on the same community compiler. Agreement cannot rule out a shared compiler error, validate every cache entry or establish reproducibility on another platform.

## What to do when it stops

- **Changed build graph.** Read the differences in `MODULE.bazel`, `.bazelversion` and the two `BUILD.bazel` files. Check dependencies, foreign code, axioms and proof options. The hashes in [review.py](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/scripts/review.py) are deliberate review points. Only update them after reviewing the new graph.
- **New source file.** Audit its role and add it to `INPUTS` before treating it as reviewed. The example intentionally checks the complete set of application files.
- **Wrong action or output.** Look at the configured target and any extra axiom list. A successful code-only build provides no proof verdict.
- **Changed inputs or different binary.** Discard the run. Identify the writer, stop simultaneous edits and rerun from a known revision.
- **Correct proof, wrong product.** Reproduce the behavior with an independent caller and determine which contract, including its model, should have ruled it out.

## What is still outside the evidence

We have no independent audit of Rattle or AnTT, verification of the source-to-MIR translation, proof that the compiler executable matches its source, or demonstration that the x86 and Linux models cover the real machine. A program can still exhaust resources. The build does not establish timing, side-channel properties, fault recovery or safe handling of hostile code.

The review is specific to this application. The scripts are readable examples for agents to adapt after inspecting the next project's dependencies and threat model. A new project requires its own decisions about inputs and acceptable assumptions.

Read the [Rattle threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md), [detailed limitations](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL_DETAILS.md) and [AnTT overview](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/overview.md). The [deployment decision](release.md) remains on hold.
