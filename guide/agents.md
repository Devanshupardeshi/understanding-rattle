# Teach a coding agent to use Rattle

An agent needs the compiler revision, a small example that builds, and a way to tell whether its work is complete. Give it an observable task and a counterexample. A request to “verify this” leaves the choice of property open.

## Start an agent session

Give your agent the [portable skill](../skills/build-rattle/SKILL.md) or open [AGENTS.md](../AGENTS.md) in a checkout. A client that supports Agent Skills can discover the `skills/build-rattle` directory when you put that directory in its configured skill location. Keep the upstream [Rattle](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md) and [AnTT](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/antt/SKILL.md) references available alongside it.

**Paste this first task into an agent with access to the repository.**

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
