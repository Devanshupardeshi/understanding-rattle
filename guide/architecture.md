# Design a Rattle application from a product brief

Begin with a real decision a user will make. In Slotplan, a build engineer wants to know which jobs fit into a worker pool. Write down what the program can actually observe. A list of proposed grants cannot tell you whether the workers exist.

## Write one acceptance example and its opposite

| Input | Required observation | Why this one matters |
| --- | --- | --- |
| `12 render=7 export=9` | render gets 7, export gets 5, 0 left | Distinguishes arrival order from equal sharing |
| `12 export=9 render=7` | export gets 9, render gets 3, 0 left | Catches accidental sorting |
| `12 render=7 render=9` | Diagnostic, exit 2, empty stdout | Resolves the ambiguity of a repeated name |
| `12 export=0` | One zero-grant row and 12 left | Preserves the caller's row count |

Turn these examples into a small interface with named errors and a success shape. Record limits and units. Ask the owner about unresolved choices that change an externally visible promise.

## Choose responsibilities before crates

| Part | What it owns | Evidence |
| --- | --- | --- |
| Input adapter | Bytes, grammar, size limits, rejection before effects | Malformed inputs including a valid prefix followed by an error |
| Domain library | A state transition over values | Functional clauses, termination, focused native cases |
| Workflow | Order, retries, atomicity, idempotence | End-to-end cases and an independent model of the whole operation |
| Output adapter | Encoding, exit status, write and flush errors | Exact bytes, nonzero exits, failed destination |
| Operator tools | Version, resource limits, rollback | Reproducible commands, artifact identity, rehearsal |

Start with a library and a binary. Add another crate when a boundary changes what a caller may assume or who owns a dependency. Give each crate a narrow API. Put shared definitions in `specs/` and proofs in `proofs/`. Keep the filenames, Bazel names and AnTT imports aligned.

## Change the product without losing its promise

Suppose you add a per-job cap of four. A job requesting nine can now receive four even when twelve slots are free. Applying the original `full` clause to nine and twelve would reject the new behavior.

1. Decide whether the output reports original demand, effective demand or both.
2. Model effective demand as the smaller of the original request and the cap. Preserve the existing allocator and pass the effective value to it.
3. Give the wrapper a clause relating both demands. Decide how the existing `plan` model receives the effective demands. Keep a record of the original request for reporting.
4. Update the independent prefix oracle to sum capped requests. Test zero, an exact cap, excess capacity and a cap above the entire available budget.
5. Version or document the interface change. Rebuild every affected caller.

This is an extension exercise. The shipped CLI takes one capacity and job arguments.

## If the next product needs persistence

An offline manifest tool might read a trusted local file, validate every line, compute a plan, and write a new snapshot. Specify how to handle an interrupted write, concurrent writers and replay. Pick a single owner for the file. If you require atomic replacement or crash durability, confirm the exact library and filesystem semantics first. A successful write alone cannot establish either.

Study the upstream [file copy](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/cp) and [save example](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/save). Test a truncated file, a full destination, a replayed request and a crash between steps. Avoid promising exactly-once behavior without a recovery protocol.

## If the next product needs a service

For an isolated experiment, separate decoding, the state owner and response encoding. Bound the frame size, queue depth and number of concurrent operations. Decide what happens on timeout after a state change. A client retry can repeat an effect. For a reservation service, record a request ID and the result together, then test a retry with the same ID and a different payload. A lock by itself settles neither replay nor persistence.

Read upstream's [queue](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/queue), [counter](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/counter) and [cancellation examples](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/cancel). Keep the preview isolated from public traffic. For an actual production system, keep supported components responsible for live work and compare a Rattle prototype with approved offline fixtures.

## Other projects to build

| Project | First property to specify | Failure to test end to end |
| --- | --- | --- |
| Build-log interval summarizer | Each covered second counts once, even for overlapping spans | An incomplete final record |
| Offline image tile planner | Every pixel belongs to exactly one tile | A final row shorter than a tile |
| Local schema migration preview | Reapplying a normalized transformation gives the same result | A duplicate key or partial output file |
| Test-suite sharder | Every test ID appears exactly once | Stable output across ties and empty shards |

For each one, turn the first property into a contract before optimizing. Validate the user-visible outcome separately.
