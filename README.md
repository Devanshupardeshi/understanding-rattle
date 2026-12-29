# Understanding Rattle

**Tell your AI coding agent what you want to build. Use `build-rattle` to turn your idea into a complete application in Anthropic’s Rattle.**

The [**build-rattle skill**](skills/build-rattle/SKILL.md) includes **[11 chapters](#choose-a-chapter)**. Your agent can consult them as it designs the application around your requirements, writes the code, connects the parts, checks AnTT contracts and tests the result.

[Install the skill](#install-the-build-rattle-skill) · [Download the skill ZIP](https://github.com/Devanshupardeshi/understanding-rattle/releases/latest) · [Read the guide](https://devanshupardeshi.github.io/understanding-rattle/) · [Contribute](CONTRIBUTING.md) · [ToolIndex directory](https://toolindex.org/)

[![Rattle proofs and tests](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml/badge.svg)](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml)
[![Guide and GitHub Pages](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/pages.yml/badge.svg)](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/pages.yml)

## Install the build-rattle skill

In Codex, paste this [skill installer](https://github.com/openai/skills) request.

```text
$skill-installer install https://github.com/Devanshupardeshi/understanding-rattle/tree/main/skills/build-rattle
```

Or use [GitHub CLI](https://cli.github.com/manual/gh_skill_install) from your project directory.

```bash
gh skill install Devanshupardeshi/understanding-rattle build-rattle --agent codex
```

For Claude Code or GitHub Copilot, replace `codex` with `claude-code` or `github-copilot`. See [installation and version pinning](guide/agents.md).

## Describe what you want

Start a new session in your project and replace the bracketed text with your own request.

```text
Use $build-rattle to build my application in Rattle.

[Describe what you want it to do.]

Implement the full workflow, test it, and show me how to run it.
Tell me which checks passed and what remains unverified.
```

Already have a specification? Point the agent to it. Working in an existing project? Tell it what to change and which behavior to preserve.

**What to expect.** Your agent should work through the requested features, integrate them into the application and give you build, run and test commands. If a dependency or platform is unsupported, it should identify the gap and explain which parts it could verify.

The skill includes the written guide. Compiling and checking proofs requires a [separate Rattle toolchain](guide/setup.md).

> [!WARNING]
> Rattle is an unaudited research preview. Keep it out of production and use trusted examples in isolation. Read [the upstream threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) and the [release review](guide/release.md).

## Choose a chapter

Read the whole guide or jump to the part your project needs. The installed skill keeps the same chapters in [`references/`](skills/build-rattle/references).

| Chapter | What it covers |
| --- | --- |
| 01 · [Setup](guide/setup.md) | Build the compiler and configure a Bazel module |
| 02 · [Language](guide/language.md) | Use syntax, ownership and the two Rattle dialects |
| 03 · [Contracts](guide/contracts.md) | Express preconditions and observable results |
| 04 · [AnTT proofs](guide/proofs.md) | Diagnose an open goal and prove a loop invariant |
| 05 · [Contract experiments](guide/experiments.md) | Find requirements that a local proof can miss |
| 06 · [Application walkthrough](guide/slotplan.md) | Follow data from input through the core to output and errors |
| 07 · [Architecture](guide/architecture.md) | Design interfaces, state, persistence and concurrency |
| 08 · [Build review](guide/review.md) | Inspect a clean build and its proof evidence |
| 09 · [Release review](guide/release.md) | Check coverage, assumptions and deployment limits |
| 10 · [Agent workflow](guide/agents.md) | Install the skill, give your agent a task and review changes |
| 11 · [Source map and FAQ](guide/reference.md) | Find the relevant upstream rules and libraries |

## For AI agents

Start with the user's requirements and the [skill instructions](skills/build-rattle/SKILL.md). When working in this repository, follow [AGENTS.md](AGENTS.md). Retrieval clients can read the [chapter index](https://devanshupardeshi.github.io/understanding-rattle/index.json), [compact map](https://devanshupardeshi.github.io/understanding-rattle/llms.txt) or [full guide with source files](https://devanshupardeshi.github.io/understanding-rattle/llms-full.txt).

## Try it in your browser

No installation is needed. Open the [interactive allocator](https://devanshupardeshi.github.io/understanding-rattle/). With the default request of 7 from a pool of 12, it shows the grant (7) and the remainder (5), and "4 of 4 clauses hold". Tick **Try a zero grant**: it shows 0 granted and 12 left, and "3 of 4 hold · full fails". Compare this with the intended pair: a zero grant leaves the request unmet.

Then open the [contract lab](https://devanshupardeshi.github.io/understanding-rattle/experiments/#clause-lab). With all four clauses checked, it reports 0 wrong answers. Untick only **full** (labelled "One limit is reached"). The lab then reports 204 wrong answers across 64 of 81 inputs, and its first example reads: "With 1 free and 1 requested, (0, 1) passes. The intended pair is (1, 0)."

With `full` off, the contract still requires the grant to be at most the budget and at most the request, and grant plus remainder to equal the budget. It no longer requires the grant to be the whole request or the whole budget, so a smaller grant can pass. [`labs/clauses.py`](labs/clauses.py) enumerates every value from 0 to 8 for the four quantities (81 inputs, 6,561 tuples) and counts the same 204 wrong tuples. This is a finite enumeration over that range, not a proof for all values and not a compiled Rattle proof; the [experiment notes](guide/experiments.md) explain the counts.

## Run Slotplan

The guide includes a working [reference application](guide/slotplan.md). Its [Rattle library](examples/slots/src/lib.rt) specifies the ordered result and remaining capacity. The [command-line adapter](examples/slotplan/src/main.rt) handles arguments, JSON and failures. [Process tests](scripts/check_cli.py) compare the executable with an independent model.

<details>
<summary>Build and check the reference implementation</summary>

After [setting up Linux and Bazel](guide/setup.md), run these commands from the repository root.

```bash
bazel run //examples/slotplan:slotplan -- 12 render=7 export=9 lint=3
bash scripts/verify.sh
python3 scripts/challenge.py
python3 labs/queue.py
```

The expected grants are 7, 5 and 0 with no capacity left. See the [experiment log](https://github.com/Devanshupardeshi/understanding-rattle/actions/runs/50607661209) and [fresh build review](guide/review.md) for the scope of the checks. CI pins an [unofficial compiler installer](https://github.com/CS21B043/setup-rattle/blob/904e1c6fca6a3562a1964d2b281451dd12ba0316/action.yml) and checks its compiler digest against [independently reported builds](https://github.com/anthropics/rattle/issues/13).

</details>

## Our experiments

Explore the [interactive allocator](https://devanshupardeshi.github.io/understanding-rattle/) or the [contract lab](https://devanshupardeshi.github.io/understanding-rattle/experiments/#clause-lab) without installing a compiler. The [experiment notes](guide/experiments.md) separate the browser model from the compiler’s verdicts.

## Contribute

If the skill misses a requirement, [open an issue](https://github.com/Devanshupardeshi/understanding-rattle/issues/new/choose) with a minimal, public-safe reproduction. To contribute a fix, pick a [good first issue](https://github.com/Devanshupardeshi/understanding-rattle/labels/good%20first%20issue) and follow the [contributor guide](CONTRIBUTING.md).

The original code and guide are [MIT licensed](LICENSE). Anthropic’s [Rattle](https://github.com/anthropics/rattle/blob/main/LICENSE), dependencies and fonts retain their own licenses.

## Maintain the guide

The Markdown in [guide/](guide/) drives the website. With Node.js 22 or newer, run `npm ci --ignore-scripts`. After editing a chapter, use `npm run sync:skill` to refresh the bundled chapters and `llms.txt`. Run `npm test` to build and check the site. The tests compare the lesson with the real Rattle source. The [Pages workflow](.github/workflows/pages.yml) publishes the generated `dist/` directory after these checks.

This project is independent of Anthropic and targets [revision 3237c1496](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56).
