"""Rebuild one trusted Slotplan commit in isolation from previous proof outputs.

Linux, Python 3.10+, Git, Bazelisk as bazel, and a matching Rattle checkout.
No checkout, runner, compiler or proof checker is made trustworthy by this script.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "3237c1496bb7566637d2bacf51c67d8c984d4e56"
COMPILER = "f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0"
BINARY = "//examples/slotplan:slotplan"
LIBRARY = "//examples/slots:slots"

# Review these four small files before accepting changes. This intentionally
# limits the example to a known build graph without FFI or optional axioms.
GRAPH = {
    "MODULE.bazel": "82c8dac4bea2b053992597836fe588e0b271aeb2a61ffc4b777fe2306cadf335",
    ".bazelversion": "ea5c03ac72d50565d704d4bb619237f8cdbd0f1f72f91c49762e66521e9a6126",
    "examples/slots/BUILD.bazel": "a3f2088242a82565ae3296430fc172a4cf9d55e5472da3921721d6ee3282d894",
    "examples/slotplan/BUILD.bazel": "cadd63325ee7b9e26a0514cec12c1870fd4e0c471a088e2ef46b148fe1f2608b",
}
INPUTS = [*GRAPH, "examples/slots/src/lib.rt", "examples/slots/specs/Lib.antt",
          "examples/slots/proofs/Lib.antt", "examples/slots/proofs/Invariants.antt",
          "examples/slotplan/src/main.rt", "examples/slotplan/src/input.rt",
          "examples/slotplan/src/report.rt", "scripts/check_cli.py", "scripts/review.py"]


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(folder, *args):
    return subprocess.check_output(["git", *args], cwd=folder)


def revision(folder):
    return git(folder, "rev-parse", "HEAD").decode().strip()


def checked_inputs(folder):
    found = {p.relative_to(folder).as_posix() for p in (folder / "examples").rglob("*")
             if p.is_symlink() or p.is_file()}
    expected = {name for name in INPUTS if name.startswith("examples/")}
    require(found == expected, f"Review changed input set: {sorted(found ^ expected)}")
    hashes = {}
    for name in INPUTS:
        file = folder / name
        require(file.is_file() and not file.is_symlink(), f"Expected regular file: {name}")
        hashes[name] = digest(file.read_bytes())
        if name in GRAPH:
            require(hashes[name] == GRAPH[name], f"Review the build graph change in {name}")
    return hashes


def snapshot(root, dest, commit):
    # Read Git objects at one immutable commit, never live working copies.
    files = git(root, "ls-tree", "-r", "-z", commit, "--", "examples", *[
        name for name in INPUTS if not name.startswith("examples/")])
    for row in files.rstrip(b"\0").split(b"\0"):
        meta, raw_name = row.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        name = raw_name.decode()
        require(name in INPUTS and kind == "blob" and mode in ("100644", "100755"),
                f"Unreviewed build input: {name}")
        file = dest / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(git(root, "cat-file", "blob", oid))
    return checked_inputs(dest)


def check_actions(graph):
    actions = graph.get("actions", [])
    require(len(actions) == 1 and actions[0].get("mnemonic") == "RattleVerdict",
            "Expected exactly one RattleVerdict for the application")
    args = actions[0].get("arguments", [])
    require(args and not any(arg.split("=")[0] in {"--axiom", "--unproved", "--unproved-module"}
                             for arg in args), "Missing verdict arguments or unexpected assumptions")


def toolchain(workspace):
    require(revision(workspace.parent) == UPSTREAM, "Wrong Rattle source revision")
    require(not git(workspace.parent, "status", "--porcelain", "--untracked-files=no"),
            "Rattle has modified tracked files")
    actual = digest((workspace / "build/rattle").read_bytes())
    require(actual == COMPILER, "Compiler differs from the reviewed community build")
    return actual


def review():
    commit = revision(ROOT)
    require(os.environ.get("GITHUB_SHA", commit) == commit, "CI checkout differs from trigger")
    workspace = Path(os.environ.get("RATTLE_WORKSPACE", ROOT.parent / "rattle/rattle")).resolve()
    compiler = toolchain(workspace)
    with tempfile.TemporaryDirectory(prefix="slotplan-review-") as tmp:
        base = Path(tmp)
        source = base / "source"
        before = snapshot(ROOT, source, commit)
        require(checked_inputs(ROOT) == before, "Uncommitted changes to the inputs")
        # No developer rc files, no cross-run Bazel output base and no prechecked library.
        launcher = ["bazel", "--ignore_all_rc_files", f"--output_base={base / 'output'}"]
        flags = [f"--override_module=rattle={workspace}", "--define=checked=off",
                 "--@rattle//bazel:max_type_depth=128", "--lockfile_mode=off"]
        env = os.environ.copy()
        env.pop("USE_BAZEL_VERSION", None)
        env["ANTT_CACHE_DIR"] = str(base / "antt-cache")
        (base / "antt-cache").mkdir()

        def bazel(command, *args, capture=False):
            run = subprocess.run([*launcher, command, *flags, *args], cwd=source,
                                 env=env, check=True, text=True, stdout=subprocess.PIPE if capture else None)
            return run.stdout

        try:
            # Query the configured target and independently require a completed build.
            actions = bazel("aquery", f'mnemonic("RattleVerdict", {BINARY})',
                            "--output=jsonproto", "--include_commandline", capture=True)
            check_actions(json.loads(actions))
            print("RattleVerdict selected for", BINARY, flush=True)
            bazel("build", LIBRARY, BINARY)
            bazel("test", "--nocache_test_results", "--test_output=errors",
                  "//examples/slots:slots_test", "//examples/slotplan:slotplan_test")
            products = bazel("cquery", BINARY, "--output=files", capture=True).splitlines()
            require(len(products) == 1 and products[0].endswith("/examples/slotplan/slotplan"),
                    f"Unexpected outputs or axiom list: {products}")
            binary = (source / products[0]).resolve(strict=True)
            require(binary.is_relative_to(base / "output"), "Executable outside fresh output base")
            artifact = digest(binary.read_bytes())
            subprocess.run([sys.executable, "-I", "scripts/check_cli.py", str(binary)],
                           cwd=source, check=True, timeout=180)
            require(artifact == digest(binary.read_bytes()), "Executable changed during checks")
            require(before == checked_inputs(source) == checked_inputs(ROOT),
                    "Review inputs changed during the build")
            require(revision(ROOT) == commit and toolchain(workspace) == compiler,
                    "Checkout or compiler changed during review")
        finally:
            subprocess.run([*launcher, "shutdown"], cwd=source, env=env, check=False)
    report = {"guide_commit": commit, "rattle_commit": UPSTREAM, "compiler_sha256": compiler,
              "inputs_sha256": before, "executable_sha256": artifact, "target": BINARY,
              "configured_action": "RattleVerdict", "build": "passed", "native_tests": "passed",
              "process_tests": "passed", "use": "trusted research only"}
    print(json.dumps(report, indent=2))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write("## Slotplan review evidence\n\n~~~json\n" + json.dumps(report, indent=2) + "\n~~~\n")
    return report


if __name__ == "__main__":
    review()
