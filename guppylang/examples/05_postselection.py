"""
Postselection: exit() and panic()
==================================
Source: https://docs.quantinuum.com/guppy/guppylang/examples/postselect.html

Demonstrates:
- exit() to terminate a shot and continue to the next (postselection)
- panic() to terminate execution with an error message
- Structs (@guppy.struct) for encoding logical qubits
- Parity checking utility function
- Array operations with qubit ownership
"""

from guppylang import guppy
from guppylang.std.builtins import array, exit, output, owned, panic
from guppylang.std.quantum import (
    collect_measurements,
    cx,
    discard,
    h,
    measure,
    measure_array,
    qubit,
    x,
)


# ── Utility: parity check ────────────────────────────────────────────────────

@guppy
def parity(bits: array[bool, 3] @owned) -> bool:
    """Compute the parity of a 3-bit array."""
    p = False
    for i in range(3):
        if bits[i]:
            p = not p
    return p


# ── Postselection with exit() ────────────────────────────────────────────────

@guppy
def postselect_zero() -> None:
    """Prepare |+⟩ and postselect on measuring 0.

    Shots that measure 1 are discarded via exit().
    Only shots measuring 0 contribute to results.
    """
    q = qubit()
    h(q)
    if measure(q).read():
        exit("Postselection rejected: measured 1")  # Discard this shot, try the next one
    output("postselected", True)


# ── Panic for unexpected errors ───────────────────────────────────────────────

@guppy
def safe_hadamard(qs: array[qubit, 4], idx: int) -> None:
    """Apply Hadamard to qs[idx] with bounds checking.

    If index is out of bounds, panic with an error message.
    """
    if idx < 0:
        panic("Index must be non-negative")
    if idx >= 4:
        panic("Index out of bounds for 4-qubit array")
    h(qs[idx])


# ── Simple Steane-like preparation with postselection ─────────────────────────

@guppy.struct
class ThreeQubitCode:
    """A simple 3-qubit repetition code struct."""
    data: array[qubit, 3]


@guppy
def prepare_repetition_code() -> ThreeQubitCode:
    """Prepare encoded |0⟩ in the 3-qubit repetition code: |000⟩."""
    qs = array(qubit() for _ in range(3))
    # |000⟩ is already the encoded |0⟩_L
    return ThreeQubitCode(qs)


@guppy
def measure_code(code: ThreeQubitCode @owned) -> None:
    """Measure all data qubits and verify the codeword."""
    bits = collect_measurements(measure_array(code.data))
    output("codeword", bits)


@guppy
def run_postselection_demo() -> None:
    """Demonstrate postselection: prepare Bell pair,
    measure first qubit, postselect on 0."""
    q0, q1 = qubit(), qubit()
    h(q0)
    cx(q0, q1)

    # Postselect: only keep shots where q0 = 0
    if measure(q0).read():
        discard(q1)
        exit("Postselection rejected: q0 measured 1")
    else:
        # If we reach here, q0 was 0 → q1 must also be 0
        output("q1_after_postselect", measure(q1).read())


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Type-check
    postselect_zero.check()
    run_postselection_demo.check()
    measure_code.check()
    print("All type-checks passed.")

    # Postselection demo
    print("\n=== Postselection: Bell state, keep q0=0 ===")
    sim = (
        run_postselection_demo.emulator(n_qubits=2)
        .stabilizer_sim()
        .with_seed(1)
        .with_shots(100)
        .run()
    )
    # Shots rejected by exit() record an "exit: ..." entry instead of the tag,
    # so filter on the tag rather than counting every entry.
    kept = [e[1] for s in sim.results for e in s.entries if e[0] == "q1_after_postselect"]
    rejected = len(sim.results) - len(kept)
    print(f"kept {len(kept)} shots, postselected out {rejected}")
    print(f"q1 outcomes among kept shots: 0={kept.count(0)}, 1={kept.count(1)} (expect all 0s)")
