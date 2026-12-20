# Production readiness and release checks

**Deployment decision for this preview — hold.** Anthropic describes Rattle as unaudited and warns against deployment and verification of untrusted code. A well-tested experimental application still inherits those constraints. See the [upstream status](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) and [known holes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL_DETAILS.md).

## Build a reviewable candidate

First run a [fresh review of the commit](review.md). Record its compiler digest and application digest. A difference between an ephemeral review build and your local build warrants investigation before you rely on the candidate.

Use the same built executable for tests and packaging. On a clean, trusted Linux checkout with the default sibling layout, run this from the repository root.

```bash
set -euo pipefail
test -z "$(git status --porcelain)"
bash scripts/verify.sh
file=$(bazel cquery --output=files //examples/slotplan:slotplan)
out=$(mktemp -d)
install -m 0755 "$file" "$out/slotplan"
git rev-parse HEAD > "$out/guide-revision.txt"
git -C ../rattle rev-parse HEAD > "$out/rattle-revision.txt"
sha256sum ../rattle/rattle/build/rattle > "$out/compiler.sha256"
(cd "$out" && sha256sum slotplan > SHA256SUMS && sha256sum -c SHA256SUMS)
"$out/slotplan" 12 render=7 export=9 lint=3
printf '%s\n' "$out"
```

Compare the executable digest with the last line from verification. Keep the build log, workflow run, assumptions and observed test results with the candidate. A digest identifies the bytes you reviewed. It cannot attest to who built them. This is an internal review bundle. Review dependency licenses and notices before distributing anything.

## Inspect the proof boundary

- Read the public clauses, imported specifications and Bazel dependency graph. Compare changes against the previous accepted behavior. Check for removed guarantees, stronger preconditions, altered defaults and newly trusted axioms.
- Inspect the actual build configuration. `proved = False`, `unproved`, `unproved_tests`, `--unproved` and `--output_groups=code` change the evidence available. A successful incremental check alone gives no final verdict.
- List foreign functions, raw pointers, resource assumptions, fallback paths and unsupported features. A foreign call can introduce an assumed contract, and upstream's executable theorem has restrictions on foreign code.
- Record the relative scope of each claim. A verified allocator can be called twice with the wrong input. Passing an example can miss an entire input class.

## Exercise operational failures

| Risk | Test or decision | Evidence to keep |
| --- | --- | --- |
| Incorrect behavior | Compare normal, extreme, generated and malformed requests with a separate oracle | A reproducible seed and the smallest mismatch |
| Broken output | Use a failing destination. Verify the consumer rejects partial data. | Exit status, stdout, stderr |
| Exhaustion | Measure peak memory and CPU at supported input limits. Exercise timeouts in isolation. | Machine, limits and observed peaks |
| Regression | Compare the same corpus on old and new builds. Separate cold builds, warm builds and runtime. | Toolchain, flags, sample count and distribution |
| Recovery | Replay a request and restore the last known candidate using compatible data. | Recovery time, data loss window and owner |
| Observability | Define counters for rejection, failure and latency. Keep sensitive inputs out of logs. | Metric definitions and a sample incident report |

Slotplan exercises functional and CLI cases, including a failed write. It has no persistence, network, telemetry or deployment target. The operational checks above describe additional evidence to collect for a product that needs them.

## Report the result to the next agent

```text
Revision and artifact digest
Toolchain source, version and platform
Commands, labels and outcomes
Properties actually checked
Cases exercised and cases omitted
Axioms, exclusions, foreign code and environmental assumptions
Remaining failure modes and owners
Deployment decision and reason
```

A deployment review must account for threat modeling, support, security updates, isolation, dependencies, monitoring, data recovery and independent review of the toolchain. A green CI job cannot remove upstream's warning. If live use is required now, keep the experimental component out of the live path.
