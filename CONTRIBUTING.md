# Contributing to Understanding Rattle

You can contribute with a browser. Try [the contract lab](https://devanshupardeshi.github.io/understanding-rattle/experiments/#clause-lab), turn off `full` and look for the first wrong result. If the explanation loses you, [open an issue](https://github.com/Devanshupardeshi/understanding-rattle/issues/new/choose) with the step, your prediction and what happened.

[Pick a good first issue](https://github.com/Devanshupardeshi/understanding-rattle/labels/good%20first%20issue) or send a small correction directly. A comment on an issue helps people avoid duplicate work. This repository covers an independent guide, its experiments, the Slotplan example and a portable skill. The Rattle compiler lives [upstream](https://github.com/anthropics/rattle).

## Choose a change

| If you want to… | Start in | Useful evidence |
| --- | --- | --- |
| Explain a confusing step | [guide](guide/) | A worked example, an upstream link or a shorter reproduction |
| Question a contract | [experiments](guide/experiments.md) | Inputs, the permitted result and the result you expected |
| Improve the browser lab | [site](site/) | Keyboard steps or a narrow-screen screenshot with the changed state |
| Exercise the CLI | [process tests](scripts/check_cli.py) | The exact arguments, expected JSON or error, and observed exit status |
| Teach an agent a new task | [skill](skills/build-rattle/SKILL.md) | A reproducible task with a way to check success |

Keep reports public-safe. Remove tokens, personal paths, client data and unrelated logs. Share only examples you have permission to publish.

## Check the part you changed

For prose, links or the site, use Node.js 22 or newer from the repository root.

```sh
npm ci --ignore-scripts
npm test
```

Edit the original Markdown in `guide/`. If you changed a chapter or its metadata, run `npm run sync:skill` before testing. Include any regenerated files under `skills/build-rattle/references/` and changes to `llms.txt`. The site build generates `dist/`. To preview it, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory dist` and visit `http://127.0.0.1:8000/`.

For the finite experiment, run `python3 labs/clauses.py` with Python 3.10+ and compare the output with [the saved counts](labs/results.json). A bounded search can show a counterexample. An exhaustive claim about the whole numeric range needs a separate argument.

For Rattle, AnTT, Bazel or behavior changes, follow [setup](guide/setup.md) and [the project checks](AGENTS.md) on an isolated x86-64 Linux host. Use trusted code only. Review unfamiliar changes before running any commands. Never weaken a contract or disable proofs to make a check pass. If you lack the toolchain, share the exact untested step so a maintainer can reproduce it after review.

## Open a pull request

1. Fork the repository and create a branch for one change. Include a small regression case when fixing behavior.
2. Link the issue if there is one. Describe what a reader or caller can now do and which checks you ran. Separate observed compiler verdicts, model predictions and proposed results.
3. Open the pull request against `main`. The publishing and native workflows run on trusted revisions. A missing check on a fork leaves the result unverified.
4. Discuss the example and its evidence respectfully. If you used an agent, review its changes and verify its claims yourself.

The project’s original code and writing are available under the [MIT License](LICENSE). Submit work you can share on those terms. Upstream projects, dependencies and fonts keep their own licenses.
