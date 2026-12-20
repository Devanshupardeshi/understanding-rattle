# Rattle source map and FAQ

This independent guide follows [Anthropic's Rattle research preview](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). When you look up a rule or diagnose a failure, match the revision of your compiler. The links below stay on the revision used by the examples.

## Which source answers my question?

| Question | Read at the pinned revision |
| --- | --- |
| What is Rattle and what is the status of the project? | [Overview and open questions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/README.md) |
| How do I bootstrap the compiler? | [Build and machine requirements](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md) |
| How do modules outside the compiler repository work? | [Outside Bazel module](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/outside) and [Bazel rules](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/bazel/rules.bzl) |
| What does this contract allow? | [Guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md), [reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md) and [statement semantics](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/statements/README.md) |
| How do I work with generated goals? | [Goal derivation](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md) and [AnTT primer](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/primer.md) |
| Can I call this method? | [core](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/core), [alloc](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/alloc) and [std](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/std) |
| How are native tests proved and run? | [Test runner](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/runner/README.md) |
| What code needs a manual proof? | [Handwritten proofs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/BY_HAND.md) |
| How far does verification go? | [Threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) and [backend refinement](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/backend/refinement/README.md) |

## What is the Rattle programming language?

Rattle is Anthropic's Rust-like systems programming research language. It combines ownership and borrowing with contracts expressed in a dependent type theory. AnTT is the proof assistant that checks proof terms. Rattle was designed with AI-assisted engineering in mind. People can write it directly too.

## Does Rattle replace Rust or Python?

The preview has its own compiler and a Rust dialect. You can reuse some Rust programming habits. Expect differences in libraries, build tools, supported targets and semantics. Python in this repository is an independent test driver. The application and its domain library are Rattle.

## Is Rattle faster than Rust?

The upstream README separates development-speed goals from preliminary performance measurements on specific programs. Neither supplies a general speed ratio. Measure the same work at the same optimization level on the same host. Separate compiler bootstrap, cold proved builds, warm rebuilds, startup and steady-state execution. Include the revision, inputs and units.

## Does a proof replace unit tests?

The checker can establish a property on an entire input domain. A test observes a particular run. If the specification permits the wrong result, a proof can still succeed. If all tests miss the relevant input, an arithmetic mistake may still survive. In [Slotplan](slotplan.md), contracts cover each grant and the ordered numeric queue. Independent executable tests check names, ordering and JSON at the CLI boundary.

## Where can I study a larger program?

In [exprc](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/exprc), trace the difference between an interpreter as the specification and a compiler as the implementation. For a common specification across different algorithms, read [zlib](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/zlib). For reasoning across numerical and physical models, read the [ray tracer](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer). Begin with the claimed theorem and the model it refers to, then follow one implementation step.
