# Understanding Rattle

**Give your coding agent a Rattle project to build and a way to check its work.** The `build-rattle` agent skill and this independent guide to Anthropic’s Rattle take you from a requirement to a working command-line application with AnTT contracts and executable tests.

[Install the skill](#install-the-build-rattle-skill) · [Read the guide](https://devanshupardeshi.github.io/understanding-rattle/) · [Try the lab](https://devanshupardeshi.github.io/understanding-rattle/experiments/#clause-lab) · [Agent tasks](guide/agents.md) · [llms.txt](llms.txt) · [Contribute](CONTRIBUTING.md)

[![Rattle proofs and tests](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml/badge.svg)](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml)
[![Guide and GitHub Pages](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/pages.yml/badge.svg)](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/pages.yml)

[Anthropic's Rattle](https://github.com/anthropics/rattle) is a Rust-like systems language. In a `.rt` file, code describes a computation and contract clauses specify what callers may rely on. AnTT checks proofs of those claims.

> [!WARNING]
> Rattle is an unaudited research preview. Keep it out of production and use trusted examples in isolation. Read [the upstream threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) and the [release review](guide/release.md).

## Install the build-rattle skill

Read [SKILL.md](skills/build-rattle/SKILL.md), then run this in your project with a [GitHub CLI that supports skills](https://cli.github.com/manual/gh_skill_install).

```bash
gh skill install Devanshupardeshi/understanding-rattle build-rattle --agent codex
```

For Claude Code or GitHub Copilot, replace `codex` with `claude-code` or `github-copilot`. [Other install options](guide/agents.md) include the Codex skill installer. The skill contains instructions and a worked test. The compiler is a [separate setup](guide/setup.md).

**Try this in a new Codex session.** The first exercise needs no compiler.

```text
Use $build-rattle. A queue has 10 slots. Jobs ask for 7, 0 and 6 in order.
A broken caller passes 10 free slots to every call. Write a test that
catches it, keep the zero row and show the fix. What can each call
prove on its own? Separate predictions from anything you actually ran.
```

<details>
<summary>Check your agent’s answer</summary>

The broken grants are `[7, 0, 6]`, which spend 13 slots. Passing the remaining balance to the next call gives `[7, 0, 3]` and leaves zero. A test should compare the **whole ordered list** and the balance. A total alone would miss a dropped zero row. See the [implementation and tests](examples/slots/src/lib.rt).

</details>

## Our experiments

**How did a proved caller spend 16 of 12 slots?** We built an intentionally wrong caller, ran it, and introduced the same mistake into a function with a queue contract. The first executable granted 7 and 9. The second build failed at the loop invariant. [Reproduce the experiment](guide/experiments.md) or [try all 16 clause combinations](https://devanshupardeshi.github.io/understanding-rattle/experiments/).

[![Fresh Rattle review](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/review.yml/badge.svg)](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/review.yml)

## What can a proof miss?

A worker pool has twelve free slots. Three jobs request seven, nine and three, in that order. The correct grants are **7, 5 and 0**.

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

Read the four promises. Remove `full` and a function that always grants zero can satisfy all the others. [Try the interactive example](https://devanshupardeshi.github.io/understanding-rattle/) or inspect [the two deliberate failures in CI](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50605584522).

Now give the correct function the original budget on every call. Each individual allocation still meets its contract. The caller overbooks the pool. Slotplan now uses [an AnTT invariant](examples/slots/proofs/Invariants.antt) to check the complete numerical queue. The [process tests](scripts/check_cli.py) independently calculate the whole queue's expected result.

The [build review](guide/review.md) explains what fresh proof outputs address. For a quick check without a compiler, run `python3 scripts/check_patterns.py examples` to find several misleading AnTT pattern shapes. Its scope is intentionally narrow.

## Run Slotplan

Use [the setup instructions](guide/setup.md) for a first build. With Bazelisk installed as `bazel` and a matching compiler in `../rattle/rattle/build/rattle`, run from this repository's root on x86-64 Linux.

```bash
bazel run //examples/slotplan:slotplan -- 12 render=7 export=9 lint=3
```

```json
{"capacity":12,"jobs":[{"name":"render","requested":7,"granted":7},{"name":"export","requested":9,"granted":5},{"name":"lint","requested":3,"granted":0}],"remaining":0}
```

The [library](examples/slots/src/lib.rt) specifies each allocation, the full ordered list of grants, its length and the final remainder. The [application](examples/slotplan/src/main.rt) validates input, preserves order, renders JSON and reports failures. It makes a plan without reserving real workers.

```bash
bash scripts/verify.sh
python3 scripts/challenge.py
python3 labs/queue.py
```

The first command runs proved builds, native tests and the compiled CLI against an independent model. The second checks that AnTT rejects two intentionally broken copies for the expected clauses. The third tests a redundant clause and the budget reset. See [the experiment log](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50607661209). CI pins an [unofficial compiler installer](https://github.com/CS21B043/setup-rattle/blob/904e1c6fca6a3562a1964d2b281451dd12ba0316/action.yml) and checks the compiler digest against [independently reported builds](https://github.com/anthropics/rattle/issues/13).

## Choose a chapter

| Goal | Read |
| --- | --- |
| Build the compiler and configure a Bazel module | [Set up Rattle](guide/setup.md) |
| Translate Rust or Python habits into Rattle | [Syntax, ownership and dialects](guide/language.md) |
| Learn `requires`, `ensures` and `#[total]` | [Your first Rattle contract](guide/contracts.md) |
| Repair an open goal and design a loop invariant | [AnTT proofs](guide/proofs.md) |
| Test a proved caller and find an underspecified requirement | [Independent experiments](guide/experiments.md) |
| Review a commit without reusing prior proof outputs | [Fresh build checks](guide/review.md) |
| Trace a real CLI from arguments to exit codes | [Slotplan walkthrough](guide/slotplan.md) |
| Design state, persistence, errors and concurrency | [Application architecture](guide/architecture.md) |
| Package a candidate and assess remaining risks | [Production readiness](guide/release.md) |
| Give an agent a feature and review its changes | [Agent tasks](guide/agents.md) |
| Find a rule, library or larger verified example | [Rattle source map and FAQ](guide/reference.md) |

## For AI agents

An agent in this checkout can start with [AGENTS.md](AGENTS.md). The [build-rattle skill](skills/build-rattle/SKILL.md) is portable. A retrieval client can use the [chapter index](https://devanshupardeshi.github.io/understanding-rattle/index.json), [compact Markdown map](https://devanshupardeshi.github.io/understanding-rattle/llms.txt) or [full text with source files](https://devanshupardeshi.github.io/understanding-rattle/llms-full.txt).

```text
Use Understanding Rattle to trace Slotplan with 12 slots and three
requests of 7, 9 and 3. Explain what each contract rules out. Show one
bug that passes all four clauses. Check the actual CLI if the toolchain
is available. Separate compiler results from predictions.
```

## Contribute

Try the [contract lab](https://devanshupardeshi.github.io/understanding-rattle/experiments/#clause-lab) and turn off `full`. Can you explain why granting zero is legal? If a step is unclear, [tell us where](https://github.com/Devanshupardeshi/understanding-rattle/issues/new/choose). To send a patch, pick a [good first issue](https://github.com/Devanshupardeshi/understanding-rattle/labels/good%20first%20issue) and follow the [contributor guide](CONTRIBUTING.md). Small examples, counterexamples and corrections are welcome.

The original code and guide are [MIT licensed](LICENSE). Anthropic’s [Rattle](https://github.com/anthropics/rattle/blob/main/LICENSE), dependencies and fonts retain their own licenses.

## Maintain the guide

The Markdown in [guide/](guide/) drives the website. With Node.js 22 or newer, run `npm ci --ignore-scripts` and `npm test` to build and check it. When chapter metadata changes, regenerate `llms.txt` with `node site/build.mjs --write-index`. The tests compare the lesson with the real Rattle source. The [Pages workflow](.github/workflows/pages.yml) publishes the generated `dist/` directory after these checks.

This project is independent of Anthropic and targets [revision 3237c1496](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56).
