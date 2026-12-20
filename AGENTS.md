# Working on Understanding Rattle

This is an independent Rattle programming guide and a runnable Bazel module. The compiler comes from [Anthropic](https://github.com/anthropics/rattle). Treat upstream as a research preview. Use trusted code in isolation.

## Pick the shortest route

- Building software with Rattle? Follow the user's requirements with [the portable skill](skills/build-rattle/SKILL.md) and [application design guide](guide/architecture.md). Use this repository's examples as references only.
- Changing a promise? Read [the contract](guide/contracts.md) and edit [the allocator](examples/slots/src/lib.rt). Explain which old clients the change affects.
- Working on an AnTT goal? Start with [the proof guide](guide/proofs.md). Use names printed by the compiler.
- Reproducing our findings? Read [the experiments](guide/experiments.md). Run `python3 labs/clauses.py` and `python3 labs/queue.py`. Check the counts against `labs/results.json`.
- Reviewing a release? Run [the fresh review](guide/review.md) on a trusted clean checkout. Check the [review gates](guide/release.md). Distinguish local proof obligations from the whole program's externally visible behavior.

## Repository checks

For a quick review of simple AnTT match arms, run `python3 scripts/check_patterns.py examples`. Run `bash scripts/verify.sh` on a prepared Linux host after any change to Rattle, AnTT, Bazel or behavior. After a successful build run `python3 scripts/challenge.py` to check the intended proof failures. Use [setup](guide/setup.md) to locate the compiler. Never hide a regression by relaxing a clause or changing proof settings. Keep the CLI grammar, JSON, error behavior and independent Python oracle aligned.

For guide changes, run `npm ci --ignore-scripts` with Node 22+. Edit the originals in `guide/`. After changing chapters or their metadata, run `npm run sync:skill` to refresh the bundled references and `llms.txt`. Include the changed files and run `npm test`. Give each claim a reproducible command or an upstream source. Label hypothetical extensions. The allocator is plain Rattle and the CLI is a Rust-dialect adapter. Their functional guarantees differ.

Report checks you ran, their results and anything blocked. A working frontend or a passing script alone gives no Rattle proof verdict.
