"""
Modifiers: control, dagger, power
==================================
Source: https://docs.quantinuum.com/guppy/language_guide/modifiers/modifiers_index.html

Demonstrates:
- `with control(...)` on single qubits and on qubit arrays
- `with dagger:` to invert a block of gates
- Combining and nesting modifiers
- Function flags: @guppy(controllable=True) / (daggerable=True) / (unitary=True)
- Higher-order Controllable / Daggerable / Unitary function parameters
- @guppy.comptime with flags
- The experimental `power` modifier
- What is rejected inside modifier blocks (and the exact errors)
"""

from guppylang import guppy
from guppylang.std.angles import angle
from guppylang.std.builtins import (
    Controllable,
    Unitary,
    array,
    control,
    dagger,
    nat,
    output,
    power,
)
from guppylang.std.quantum import (
    discard,
    discard_array,
    h,
    measure,
    qubit,
    rx,
    s,
    x,
)


# ── Control: single qubits and arrays ────────────────────────────────────────

@guppy
def c2x(c0: qubit, c1: qubit, target: qubit) -> None:
    """A Toffoli, built by controlling an X on two qubits.

    Controls are borrowed — they are still usable after the block.
    """
    with control(c0, c1):
        x(target)


@guppy
def cnx[n: nat](controls: array[qubit, n], target: qubit) -> None:
    """An n-controlled X, generic in the number of controls."""
    with control(controls):
        x(target)


# ── Dagger: note there are no parentheses ────────────────────────────────────

@guppy
def sh(q: qubit) -> None:
    """s then h."""
    s(q)
    h(q)


@guppy
def sh_dagger(q: qubit) -> None:
    """The inverse of `sh`: the body is reversed and each gate inverted.

    Emits `h(q); sdg(q)` — so sh() followed by sh_dagger() is the identity.
    """
    with dagger:
        s(q)
        h(q)


# ── Combining and nesting modifiers ──────────────────────────────────────────

@guppy
def combined(c: qubit, q: qubit) -> None:
    """Modifiers can be stacked on a single `with` line."""
    with control(c), dagger:
        h(q)
        s(q)


@guppy
def doubly_controlled_inverse(c0: qubit, c1: qubit, q: qubit) -> None:
    """...or nested. Resolution proceeds innermost-first."""
    with control(c0):
        with dagger:
            with control(c1):
                h(q)
                s(q)


# ── Classical control flow inside a control block ────────────────────────────
# The classical condition is evaluated UNcontrolled; the control is then pushed
# down onto every quantum operation the branch produces. These two are equivalent.

@guppy
def control_if(c: qubit, q: qubit, flag: bool) -> None:
    with control(c):
        if flag:
            h(q)
        else:
            x(q)


@guppy
def pushed_control_if(c: qubit, q: qubit, flag: bool) -> None:
    if flag:
        with control(c):
            h(q)
    else:
        with control(c):
            x(q)


@guppy
def control_assignment(c: qubit, q: qubit) -> None:
    """A purely classical assignment inside the block is NOT controlled."""
    with control(c):
        theta = angle(1 / 4)  # plain classical work, no controlled op emitted
        rx(q, theta)          # this one is controlled


# ── Function flags ───────────────────────────────────────────────────────────

@guppy(controllable=True)
def only_controllable(q: qubit) -> None:
    """Callable inside `with control(...)` blocks."""
    h(q)


@guppy(daggerable=True)
def only_daggerable(q: qubit) -> None:
    """Callable inside `with dagger:` blocks."""
    s(q)


@guppy(unitary=True)
def flagged_unitary(q: qubit) -> None:
    """`unitary=True` == controllable + daggerable, so it works in both."""
    h(q)
    s(q)


@guppy(daggerable=True)
def daggerable_classical_helper() -> int:
    """Even a purely classical helper needs the flag to be called from `dagger`.

    This is the key asymmetry: `control` blocks accept unflagged classical
    functions, `dagger` blocks do not.
    """
    return 0


@guppy
def calls_flagged(c: qubit, q: qubit) -> None:
    with control(c), dagger:
        flagged_unitary(q)


# ── Higher-order modifiers ───────────────────────────────────────────────────
# Annotate a function parameter with Controllable / Daggerable / Unitary to
# modify a function passed in as an argument.

@guppy
def apply_controlled(op: Controllable[[qubit], None], c: qubit, q: qubit) -> None:
    with control(c):
        op(q)


@guppy
def apply_controlled_dagger(op: Unitary[[qubit], None], c: qubit, q: qubit) -> None:
    with control(c), dagger:
        op(q)


@guppy
def use_higher_order(c: qubit, q: qubit) -> None:
    # `flagged_unitary` satisfies both parameter protocols.
    apply_controlled(flagged_unitary, c, q)
    apply_controlled_dagger(flagged_unitary, c, q)


# ── Comptime functions with flags ────────────────────────────────────────────
# Branches ARE allowed here: the control flow is resolved at compile time,
# before any quantum operation is emitted.

CHOOSE_H = True  # Ordinary Python configuration, known during tracing.

@guppy.comptime(unitary=True)
def choose_gate(q: qubit) -> None:
    if CHOOSE_H:
        h(q)
    else:
        x(q)


@guppy
def modified_comptime_call(c: qubit, q: qubit) -> None:
    with control(c), dagger:
        choose_gate(q)


# ── A runnable program: controlled-Z built from control + a Toffoli ──────────

@guppy
def main() -> None:
    """Prepare |11> controls, apply c2x, and confirm the target flipped."""
    c0, c1, t = qubit(), qubit(), qubit()
    x(c0)
    x(c1)
    c2x(c0, c1, t)          # both controls are |1> -> t flips to |1>
    output("toffoli_target", measure(t).read())

    # Array-controlled X with all controls |1>.
    ctrls = array(qubit() for _ in range(3))
    for i in range(3):
        x(ctrls[i])
    t2 = qubit()
    cnx(ctrls, t2)
    output("cnx_target", measure(t2).read())
    discard_array(ctrls)

    # sh followed by its dagger is the identity, so this measures 0.
    q = qubit()
    sh(q)
    sh_dagger(q)
    output("sh_then_dagger", measure(q).read())

    discard(c0)
    discard(c1)


# ── The experimental `power` modifier ────────────────────────────────────────
# `with power(n):` repeats the body n times. It is gated behind the experimental
# feature flag — without enable_experimental_features() it does not compile.

from guppylang.experimental import enable_experimental_features  # noqa: E402

enable_experimental_features()


@guppy
def repeat_h(q: qubit) -> None:
    with power(3):
        h(q)


@guppy
def controlled_power(c: qubit, q: qubit) -> None:
    """`power` composes with the other modifiers."""
    with control(c), power(2):
        h(q)


# ── What is rejected (documented, not executed) ──────────────────────────────
#
# Inside `control`: allocation, measurement, reset, discard.
#
#     @guppy
#     def bad_control(c: qubit) -> None:
#         with control(c):
#             q = qubit()          # Error: Control constraint violation
#             measure(q)
#
# Inside `dagger`: branches, loops, output/panic/exit, and calls to any
# function that is not flagged daggerable.
#
#     @guppy
#     def bad_dagger(q: qubit, flag: bool) -> None:
#         with dagger:
#             if flag:             # Error: Invalid expression in dagger
#                 h(q)
#
#     @guppy
#     def bad_dagger_call(q: qubit) -> None:
#         with dagger:
#             unflagged(q)         # Error: Dagger constraint violation
#
# Flags are verified when checked or compiled:
#
#     @guppy(controllable=True)
#     def bad_flag() -> None:
#         q = qubit()              # Error: Control constraint violation
#         measure(q)
#
# And capabilities are checked at higher-order call sites:
#
#     apply_controlled(only_daggerable, c, q)
#                                      # Error: Missing protocol implementation


if __name__ == "__main__":
    for fn, name in [
        (c2x, "c2x"),
        (cnx, "cnx"),
        (sh_dagger, "sh_dagger"),
        (combined, "combined"),
        (doubly_controlled_inverse, "doubly_controlled_inverse"),
        (control_if, "control_if"),
        (pushed_control_if, "pushed_control_if"),
        (control_assignment, "control_assignment"),
        (only_controllable, "only_controllable"),
        (only_daggerable, "only_daggerable"),
        (flagged_unitary, "flagged_unitary"),
        (daggerable_classical_helper, "daggerable_classical_helper"),
        (calls_flagged, "calls_flagged"),
        (apply_controlled, "apply_controlled"),
        (use_higher_order, "use_higher_order"),
        (modified_comptime_call, "modified_comptime_call"),
        (repeat_h, "repeat_h (experimental power)"),
        (controlled_power, "controlled_power (experimental power)"),
    ]:
        fn.check()
        print(f"  type-checked: {name}")

    print("\nEmulating main() ...")
    sim = main.emulator(n_qubits=8).with_seed(7).with_shots(20)
    results = list(sim.run().results)

    for key in ("toffoli_target", "cnx_target", "sh_then_dagger"):
        vals = [dict(r.entries)[key] for r in results]
        print(f"  {key}: {set(vals)}")

    print("\nExpected: toffoli_target={1}, cnx_target={1}, sh_then_dagger={0}")
