"""
Protocols: structural typing for generic Guppy code
====================================================
Source: https://docs.quantinuum.com/guppy/language_guide/protocols.html

Demonstrates:
- @guppy.protocol / @guppy.require to declare a protocol
- Structural implementation — no `implements` clause needed
- Protocols as generic bounds, and the bare-name shorthand
- Combining protocol bounds with Copy / Drop
- Dunder protocols satisfied by built-in types (and the `+` sugar limitation)
- Generic protocols parameterized by a nat, used for pluggable state prep
"""

from typing import Self

from guppylang import guppy
from guppylang.std.builtins import Function, array, nat, output
from guppylang.std.lang import Copy, Drop
from guppylang.std.quantum import h, measure_array, qubit


# ── A minimal protocol ───────────────────────────────────────────────────────
# No fields; every required method takes `self` and has an empty body.

@guppy.protocol
class Duck:
    @guppy.require
    def quack(self: Self) -> str: ...


# ── Implementing it: nothing to declare, just define the method ──────────────

@guppy.struct(frozen=True)
class LittleGrebe:
    @guppy
    def quack(self: Self) -> str:
        return "weet-weet-weet"


@guppy.struct(frozen=True)
class Mallard:
    @guppy
    def quack(self: Self) -> str:
        return "quack"


# ── Using a protocol as a bound ──────────────────────────────────────────────

@guppy
def consume_duck_and_quack[T: Duck](t: T) -> str:
    return t.quack()


@guppy
def shorthand(d: Duck) -> str:
    """Bare-name shorthand — expands to `def shorthand[T: Duck](d: T) -> str`."""
    return d.quack()


@guppy
def quack_grebe() -> str:
    """Both structs satisfy Duck structurally, via either spelling.

    NOTE: these are type-checked but not emulated. Guppy's runtime `str` is
    deliberately minimal — no `+`, no `len()`, and `output()` has no `str`
    overload — so strings mostly serve `panic()` / `exit()` messages.
    """
    return consume_duck_and_quack(LittleGrebe())


@guppy
def quack_mallard() -> str:
    return shorthand(Mallard())


# ── Combining bounds with Copy / Drop (from guppylang.std.lang) ──────────────

@guppy
def multi_bound[T: (Duck, Copy, Drop)](t: T) -> str:
    a = t  # copying requires the Copy bound
    return a.quack()


# ── Dunder protocols: built-in types satisfy them automatically ──────────────

@guppy.protocol
class Addable:
    @guppy.require
    def __add__(self: Self, other: Self) -> Self: ...


@guppy
def add_two[T: Addable](x: T, y: T) -> T:
    # NOTE: `x + y` does NOT work here — requiring __add__ does not enable the
    # operator sugar inside a generic function. Call the dunder explicitly.
    return x.__add__(y)


@guppy
def add_ints() -> None:
    output("sum", add_two(2, 3))  # int satisfies Addable


# ── A protocol method that takes arguments ───────────────────────────────────

@guppy.protocol
class Scaler:
    @guppy.require
    def scale(self: Self, k: int) -> int: ...


@guppy.struct(frozen=True)
class Doubler:
    base: int

    @guppy
    def scale(self: Self, k: int) -> int:
        return self.base * k


@guppy
def use_scaler(s: Scaler) -> int:
    return s.scale(5)


# ── Generic protocol: pluggable state preparation ────────────────────────────

@guppy.protocol
class StatePrep[N: nat]:
    @guppy.require
    def prep(self: Self) -> array[qubit, N]: ...


@guppy.struct(frozen=True)
class DummyStatePrep[N: nat]:
    @guppy
    def prep(self: Self) -> array[qubit, N]:
        return array(qubit() for _ in range(N))


@guppy
def process[N: nat](
    p: StatePrep[N], hadamard_test: Function[[array[qubit, N]], None]
) -> None:
    """Accepts any state-prep strategy plus a routine to run on the register."""
    qs = p.prep()
    hadamard_test(qs)
    b = measure_array(qs)[0]
    output("ancilla_measurement", b.read())


@guppy
def all_h[N: nat](qs: array[qubit, N]) -> None:
    # A borrowed qubit array is indexed, not iterated — `for q in qs` would try
    # to take ownership and fails with "Not owned".
    for i in range(N):
        h(qs[i])


# ── Runnable entrypoint ──────────────────────────────────────────────────────

@guppy
def main() -> None:
    add_ints()
    output("scaled", use_scaler(Doubler(3)))
    # Explicit type application is required when constructing a generic struct.
    process(DummyStatePrep[3](), all_h)


# ── What is rejected (documented, not executed) ──────────────────────────────
#
# A type missing a required method is rejected at the call site:
#
#     @guppy.struct(frozen=True)
#     class Rock:
#         @guppy
#         def roll(self: Self) -> str:
#             return "nope"
#
#     @guppy
#     def broken() -> str:
#         return consume_duck_and_quack(Rock())
#                # Error: Protocol member implementation missing
#
# Operator sugar is not enabled by requiring the dunder:
#
#     @guppy
#     def add_sugar[T: Addable](x: T, y: T) -> T:
#         return x + y          # Error: Operator not defined
#
# Protocols may not have fields, and required methods may not have bodies.


if __name__ == "__main__":
    for fn, name in [
        (consume_duck_and_quack, "consume_duck_and_quack"),
        (shorthand, "shorthand"),
        (quack_grebe, "quack_grebe"),
        (quack_mallard, "quack_mallard"),
        (multi_bound, "multi_bound"),
        (add_two, "add_two"),
        (add_ints, "add_ints"),
        (use_scaler, "use_scaler"),
        (process, "process (generic protocol)"),
        (all_h, "all_h"),
    ]:
        fn.check()
        print(f"  type-checked: {name}")

    print("\nEmulating main() ...")
    sim = main.emulator(n_qubits=4).with_seed(3).with_shots(5)
    results = list(sim.run().results)
    print("  first shot:", dict(results[0].entries))
