"""Check failures & change detection without requiring a Linux compiler."""
from pathlib import Path
import shutil
import tempfile
import unittest

import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in review.INPUTS:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(review.ROOT / name, self.root / name)
        self.initial = review.checked_inputs(self.root)

    def test_changed_graph(self):
        for edit in ["proved = False", "unproved = ['module']", "axioms = ['Prim.Axiom.lem']",
                     "cc_deps = []", "proves_on_build = False"]:
            with self.subTest(edit=edit):
                file = self.root / "examples/slots/BUILD.bazel"
                file.write_text(f"rattle_library(name = 'slots', {edit})\n", encoding="utf8")
                with self.assertRaisesRegex(RuntimeError, "build graph"):
                    review.checked_inputs(self.root)

    def test_source_edit_changes_manifest(self):
        file = self.root / "examples/slots/src/lib.rt"
        file.write_bytes(file.read_bytes() + b"// saved during check\n")
        self.assertNotEqual(self.initial, review.checked_inputs(self.root))

    def test_unreviewed_sources(self):
        (self.root / "examples/slots/src/extra.rt").touch()
        with self.assertRaisesRegex(RuntimeError, "input set"):
            review.checked_inputs(self.root)

    def test_missing_proof(self):
        (self.root / "examples/slots/proofs/Invariants.antt").unlink()
        with self.assertRaisesRegex(RuntimeError, "input set"):
            review.checked_inputs(self.root)

    def test_verdict_required(self):
        verdict = {"mnemonic": "RattleVerdict", "arguments": ["rattle", "verdict"]}
        review.check_actions({"actions": [verdict]})
        for wrong in [[], [verdict, verdict], [{"mnemonic": "RattlePublish"}],
                      [dict(verdict, arguments=[])],
                      [dict(verdict, arguments=["rattle", "--axiom", "Prim.Axiom.lem"])],
                      [dict(verdict, arguments=["rattle", "--unproved-module=f"])]]:
            with self.subTest(actions=wrong), self.assertRaises(RuntimeError):
                review.check_actions({"actions": wrong})


if __name__ == "__main__":
    unittest.main(verbosity=2)
