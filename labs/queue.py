"""Compare a callable allocator with a specified queue on the same input.

Run in a trusted checkout after scripts/verify.sh. Temporary packages are
removed on exit. No application or proof file in examples/ is changed.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SLOTS = ROOT / "examples/slots"


def bazel(command, label, *options):
    flags = []
    if workspace := os.environ.get("RATTLE_WORKSPACE"):
        flags.append("--override_module=rattle=" + workspace)
    return subprocess.run(
        ["bazel", command, *flags, *options, label], cwd=ROOT,
        capture_output=True, text=True, timeout=900,
    )


def success(result):
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout.strip()


def implied_budget():
    # Only this temporary copy omits the explicit inequality. A separate
    # caller must still prove it from the remaining public clauses.
    with tempfile.TemporaryDirectory(dir=ROOT / "examples", prefix="derived_") as directory:
        package = Path(directory)
        shutil.copytree(SLOTS, package, dirs_exist_ok=True)
        path = package / "src/lib.rt"
        source = path.read_text(encoding="utf-8")
        clause = "    ensures budget { result.0 ≤ free }\n"
        if source.count(clause) != 1:
            raise RuntimeError("Review the allocation clauses")
        caller = """
#[total]
pub fn observed_grant(free: u32, want: u32) -> u32
    ensures { result ≤ free }
{
    let (value, _) = allocate(free, want);
    value
}
"""
        path.write_text(source.replace(clause, "") + caller, encoding="utf-8")
        success(bazel("build", f"//examples/{package.name}:slots"))
        print("EXPERIMENT Caller proved its budget bound without the separate budget clause.")


def wrong_caller():
    # Intentionally supply 12 to BOTH calls. The binary has no functional
    # contract about the two calls together. Request an ordinary proved build.
    with tempfile.TemporaryDirectory(dir=ROOT / "examples", prefix="caller_") as directory:
        package = Path(directory)
        (package / "src").mkdir()
        (package / "BUILD.bazel").write_text(
            'load("@rattle//bazel:rules.bzl", "rattle_binary")\n'
            'rattle_binary(name = "caller", deps = ["//examples/slots:slots", "@rattle//library/std"])\n',
            encoding="utf-8",
        )
        (package / "src/main.rt").write_text(
            """use slots::allocate;

#[unconfined]
fn main() {
    let (first, _) = allocate(12, 7);
    let (second, _) = allocate(12, 9);
    println!("{} {}", first, second);
}
""", encoding="utf-8")
        label = f"//examples/{package.name}:caller"
        success(bazel("build", label))
        binary = ROOT / success(bazel("cquery", label, "--output=files"))
        text = subprocess.check_output([binary], text=True, timeout=5)
        if text != "7 9\n":
            raise AssertionError(f"Unexpected observation {text!r}")
        print("EXPERIMENT Proved caller without a queue clause granted 7 and 9 from 12.")


def reset_in_loop():
    # Start with the exact real package. First establish it works at this path.
    with tempfile.TemporaryDirectory(dir=ROOT / "examples", prefix="queue_") as directory:
        package = Path(directory)
        shutil.copytree(SLOTS, package, dirs_exist_ok=True)
        label = f"//examples/{package.name}:slots"
        success(bazel("build", label))
        path = package / "src/lib.rt"
        source = path.read_text(encoding="utf-8")
        line = "let (grant, left) = allocate(free, want);"
        if source.count(line) != 1:
            raise RuntimeError("The loop changed. Review the experiment.")
        path.write_text(source.replace(line, line.replace("(free,", "(capacity,")), encoding="utf-8")
        result = bazel("build", label)
        report = result.stdout + result.stderr
        evidence = [line.strip() for line in report.splitlines()
                    if "goal " in line and "loop-want" in line]
        if not result.returncode or not evidence:
            raise AssertionError("Expected a queue invariant failure.\n" + report)
        print("EXPERIMENT AnTT rejected the reset in the specified loop:", evidence[0])


if __name__ == "__main__":
    implied_budget()
    wrong_caller()
    reset_in_loop()
