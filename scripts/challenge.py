"""Show that a wrong implementation fails its designated proof obligation.

Create temporary Bazel packages beside the example, preserving the original.
Run after the positive build, on a trusted checkout with the Linux toolchain.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/slots"
flags = []
if workspace := os.environ.get("RATTLE_WORKSPACE"):
    flags.append("--override_module=rattle=" + workspace)


def challenge(clause, original, replacement):
    with tempfile.TemporaryDirectory(dir=ROOT / "examples", prefix="trial_") as tmp:
        package = Path(tmp)
        shutil.copytree(SOURCE, package, dirs_exist_ok=True)
        path = package / "src/lib.rt"
        code = path.read_text(encoding="utf-8")
        if code.count(original) != 1:
            raise RuntimeError("Update the mutation for the current allocator")
        path.write_text(code.replace(original, replacement), encoding="utf-8")
        label = f"//examples/{package.name}:slots"
        rejection = subprocess.run(
            ["bazel", "build", *flags, label], cwd=ROOT,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600,
        )
        lines = [line for line in rejection.stdout.splitlines()
                 if f"returns-clause-{clause}" in line]
        if rejection.returncode == 0 or not lines:
            print(rejection.stdout)
            raise AssertionError(f"Expected an open goal for {clause}")
        print(f"Rejected mutation for {clause} with {lines[0].strip()}")


if __name__ == "__main__":
    challenge("full", "(want, free - want)", "(0, free)")
    challenge("balance", "(want, free - want)", "(want, 0)")
