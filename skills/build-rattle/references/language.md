# Rattle syntax for Rust and Python developers

Read a `.rt` file in two passes. First follow the executable code and its ownership rules. Then read each clause as a statement for the proof assistant. A name that exists in one context may be absent from the other.

## Language map

| Intent | In code | In an AnTT clause |
| --- | --- | --- |
| Compare values | `a == b` evaluates to a boolean | `a ≡ b` is a proposition |
| Require two facts | `a && b` combines booleans | `P × Q` combines proofs |
| Offer two cases | `if ... else ...` chooses a path | `P ⊎ Q` admits a proof of either side |
| Apply a function | `allocate(free, want)` | `specs.grant free want` for a separately defined model |
| Read the first result | `pair.0` | `result.0` |
| Read borrowed data | `xs.len()` for `xs: &[u32]` | `length xs.now` |
| Describe mutation | `*free = next` for `free: &mut u32` | `free.old` at entry and `free.new` when the borrow ends |
| Check a flag | `if ready { ... }` | `ready ≡ true` |
| Handle an integer | `u32` or `i32` | `ℕ` or `ℤ` with signed operations such as `+ℤ` |

AnTT expressions use spaces around operators. In a proof file import names explicitly, including operators. In a clause you also have the generated prelude, `specs` and `types`. A model in `specs/Lib.antt` can define a mathematical operation. You cannot execute the Rattle body inside a contract.

## Put the dialect on purpose

[Slotplan's entry point](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slotplan/src/main.rt) sets `#![dialect(Rust)]` for argument parsing, formatting and I/O. [Its allocation library](https://github.com/Devanshupardeshi/understanding-rattle/blob/main/examples/slots/src/lib.rt) uses plain Rattle. Both participate in a proved build. Selecting a dialect and disabling proofs are separate decisions.

| Choice | Use it for | What to check |
| --- | --- | --- |
| Plain `.rt` | State transitions and precise promises | Ordinary addition, subtraction, narrowing casts and indexing generate obligations. An index must be in bounds. A divisor must be valid. |
| Rust dialect | Adapters and migration from familiar Rust | Overflow or indexing errors can panic. Every declared type supports dropping. Review [the differences from Rust](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/dialect/README.md). |
| AnTT `.antt` | Definitions, invariants and proofs | Select native naturals for ordinary machine-integer arithmetic. `std.Nat` is a different type. |

Rattle has its own compiler and library. Expect gaps when porting Rust. Verify a method and its contract in the [library sources](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library). There is no Cargo registry for Rattle crates. An upstream Cargo step builds AnTT during bootstrap.

## Track who owns the value

Passing a value by ownership lets the callee consume it. `&T` lends a shared view. `&mut T` gives one writer access. In plain Rattle a new type starts linear. Its owner must account for it. A type implementing `Drop` may go out of scope. A `Copy` type can also be duplicated. When designing a reservation token, decide whether silently discarding it should be legal before deriving `Drop`.

For a reader, this signature says the call borrows the list.

```rattle
fn first(xs: &[u32]) -> u32
    requires { 0 < length xs.now }
{
    xs[0]
}
```

This sketch requires the caller to prove the list is nonempty. It says nothing about the returned value to a caller. To describe it, import a list lookup in a `ghost` block and relate the lookup to `Some result`. If callers should be allowed to pass an empty list, change the API to return an `Option` and specify both cases.

## Make a model

Here is an optional model for the first component of an allocation. Put this exercise in `specs/Lib.antt` of a fresh library.

```antt
from Prim.Native.Nat use ℕ
from native.Bool use ltb
from std.Bool use cond

abbrev pub grant : ℕ → ℕ → ℕ
grant free want = cond (ltb want free) want free
```

An `ensures { result.0 ≡ specs.grant free want }` clause can refer to this definition. It still says nothing about `result.1`. Keep the balance clause. An independent model is especially useful when a fast implementation follows a different algorithm.

## Recognize three kinds of failure

1. `want - free` in the smaller-request branch can underflow. Fix the order of the operands. Natural subtraction in a specification stops at zero. It cannot excuse machine underflow.
2. A function returning `false` can satisfy an implication whose premise is `result ≡ true`. Describe the false case as well.
3. A verified Rust-dialect adapter can panic. Check the error path explicitly, run it, and add a stronger contract where required.

Read the [language guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md), the [reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md) and the [AnTT primer](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/primer.md) for the full rules.
