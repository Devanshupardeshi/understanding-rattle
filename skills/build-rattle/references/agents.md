# Teach a coding agent to use Rattle

Start with your idea or an existing specification. The `build-rattle` skill guides an agent through the entire application, from the behavior you want to the code, tests and instructions for running it. All 11 chapters travel with the skill so the agent can look up a particular rule as it works.

## Start an agent session

Read the [portable skill](../SKILL.md). If you already have this project open, you can start from [AGENTS.md](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/AGENTS.md) without installing anything.

To use the skill in another project, pick **one** install method. With a [recent GitHub CLI](https://cli.github.com/manual/gh_skill_install), run these commands from that project. The preview lets you inspect the files before installing.

```bash
gh skill preview Devanshupardeshi/understanding-rattle build-rattle
gh skill install Devanshupardeshi/understanding-rattle build-rattle --agent codex
```

Use `--agent claude-code` for Claude Code or `--agent github-copilot` for GitHub Copilot. To pin a [published release](https://github.com/Devanshupardeshi/understanding-rattle/releases), append its tag to the skill name, as in `build-rattle@v0.2.0`.

For a local copy, point GitHub CLI directly at the `skills` directory. After a website build, the repository root also contains a generated `dist/SKILL.md` that local discovery can mistake for the installable skill.

```bash
gh skill install ./skills build-rattle --from-local --agent codex
```

If your CLI has no `gh skill` command, paste this into Codex using the [built-in skill installer](https://github.com/openai/skills).

```text
$skill-installer install https://github.com/Devanshupardeshi/understanding-rattle/tree/main/skills/build-rattle
```

For a manual install, copy the entire [build-rattle folder](https://github.com/Devanshupardeshi/understanding-rattle/tree/main/skills/build-rattle) into your client's skills directory. Compiling Rattle also requires the [Linux toolchain](setup.md).

## Start with your own requirements

Open a fresh session in your project. Use your own words or point your agent to a specification you have already written.

```text
Use $build-rattle to build my application in Rattle from these requirements.
[Describe the application or point to your specification.]
Implement the requested features, integrate them, test the full workflow
and tell me how to run it. Separate tested results from assumptions.
```

Check the application through its actual interface. If the agent reports success, ask which test covers each important behavior and which assumptions remain. The compiler can only check the properties the program specifies.

For language details, consult the upstream [Rattle](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md) and [AnTT](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/antt/SKILL.md) references at the matching revision.

## Optional exercises with the reference code

The exercises below use the Understanding Rattle repository. They are separate from your application.

```text
Read AGENTS.md and the build-rattle skill. Trace slotplan with capacity 12
and jobs render=7 export=9 lint=3. Predict stdout and the exit status.
Locate the four clauses for one allocation. Identify one bug in the CLI
that those clauses cannot catch. Run bash scripts/verify.sh if this host
has the pinned Linux toolchain. Report observed results separately from
predictions. Leave the source unchanged for this exercise.
```

Expected reasoning includes a remainder of five after render, a grant of five for export, an explicit zero for lint and a final remainder of zero. A caller that accidentally resets the budget before each job could still make only individually valid calls.

## Give the agent a feature with a real acceptance test

```text
Add an optional per-job limit to the planning CLI. Existing invocations
must produce byte-identical output. With a cap of 4 and capacity 12,
render=7 export=9 lint=3 must grant 4, 4, 3 and leave 1. Preserve original
requests in the report. Reject a malformed cap without writing a plan.
Keep the existing allocation contract. Specify the new decision, run
the native and process tests, and list any assumptions or open goals.
```

Look for a new boundary between requested and effective demand, a test where the cap exceeds capacity, and a test that covers cap zero. The [architecture chapter](architecture.md) explains the design. This feature is an exercise.

## Ask a second agent for a review

```text
Review the patch as a caller. Compare the old and new clauses, models,
Bazel flags and tests. Try a constant-zero implementation and a queue
that reverses its inputs on a disposable copy. For each bug, identify
whether a contract, an executable test, both or neither should catch it.
Preserve the original tree. Include commands and the first failing fact.
```

## Decide whether the answer is good enough

| Question | Evidence to ask for |
| --- | --- |
| Did it build the requested program? | Commit, compiler source, labels and exit statuses |
| Did it preserve the interface? | Original and new fixtures, exact stdout and error behavior |
| Did it prove the requested property? | The actual clauses, their scope and the normal build result |
| Did it tolerate failure? | Malformed input, resource boundaries and output failure |
| Can another agent continue? | Changed files, remaining goals, assumptions and the next command |

A useful handoff is short. “The compiler checked the allocator and the ordered queue against their models. The process tests compared JSON with a prefix-sum oracle. We have no theorem about serialized output.” Each sentence makes a claim a reviewer can check.
