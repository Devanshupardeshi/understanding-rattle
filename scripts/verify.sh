#!/usr/bin/env bash
# Run from the guide repository. Use the same sequence locally and on Actions.
set -euo pipefail
cd "$(dirname "$0")/.."
flags=()
if [[ -n "${RATTLE_WORKSPACE:-}" ]]; then
    flags+=(--override_module="rattle=$RATTLE_WORKSPACE")
fi
bazel build "${flags[@]}" //examples/slots:slots //examples/slotplan:slotplan
bazel test "${flags[@]}" //examples/slots:slots_test //examples/slotplan:slotplan_test
binary=$(bazel cquery "${flags[@]}" --output=files //examples/slotplan:slotplan)
test -x "$binary"
python3 scripts/check_cli.py "$binary"
sha256sum "$binary"
