# Understanding Rattle

An independent guide to the **Rattle programming language** for AI coding agents and developers. Start with a small program, state what it must do in AnTT, and use Bazel to check the result.

[![Rattle proofs and tests](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml/badge.svg)](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml)

[Anthropic's Rattle](https://github.com/anthropics/rattle) is a Rust-like systems language with dependent types. Its research preview has [known limitations](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md). Use trusted examples in isolation. Keep the preview out of production.

## First exercise

A queue has 12 free worker slots. The first job asks for 7, the second for 9. How many can the second job take?

Read [the four clauses](examples/slots/src/lib.rt) before reading the body. Budget and request put upper bounds on a grant. Full requires it to hit one of those bounds. Balance tells the next caller exactly how much remains. The answers are 7 and 5, leaving 0.

With [Rattle built from source](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source) in a sibling `../rattle` checkout, run these commands on x86-64 Linux.

```sh
bazel build //examples/slots:slots
bazel test //examples/slots:slots_test
```

The build asks AnTT to check the obligations. The tests execute concrete cases. [CI](.github/workflows/rattle.yml) uses a pinned, unofficial compiler whose digest matches [independent build reports](https://github.com/anthropics/rattle/issues/13).
