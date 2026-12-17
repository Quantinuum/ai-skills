"""
Debugging with state_output Statements
========================================
Source: https://docs.quantinuum.com/guppy/guppylang/examples/state_results.html

Demonstrates:
- state_output() to capture intermediate statevector snapshots
- Inspecting quantum state during emulation (emulator-only feature)
- PartialVector and state_distribution() API
- Debug workflow for quantum programs
"""

from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.debug import state_output
from guppylang.std.platform import barrier
from guppylang.std.quantum import qubit, h, cx, measure


@guppy
def debug_bell_state() -> None:
    """Create a Bell state and inspect it at various points.

    state_output() captures the statevector of specified qubits
    during emulation. This is invaluable for debugging.
    """
    q0 = qubit()
    q1 = qubit()

    # Checkpoint 1: both qubits in |0⟩
    state_output("initial_q0", q0)

    # Apply Hadamard to q0
    h(q0)
    state_output("after_h_q0", q0)  # Should be |+⟩

    # Entangle with CNOT
    cx(q0, q1)
    barrier(q0, q1)
    state_output("bell_q0", q0)  # Now entangled — partial trace
    barrier(q0, q1)  # Keep measurement of q1 after the snapshot, too.

    # Measure
    output("q0", measure(q0).read())
    output("q1", measure(q1).read())


@guppy
def debug_superposition() -> None:
    """Demonstrate statevector inspection for a single qubit."""
    q = qubit()

    state_output("zero", q)    # |0⟩
    h(q)
    state_output("plus", q)    # |+⟩ = (|0⟩ + |1⟩)/√2

    output("measurement", measure(q).read())


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Debug: Single Qubit Superposition ===")
    sim = debug_superposition.emulator(n_qubits=1).with_seed(1).run()

    # Access state results
    for tag, vec in sim.partial_states()[0]:
        print(f"  {tag}: {vec}")

    print("\n=== Debug: Bell State ===")
    sim = debug_bell_state.emulator(n_qubits=2).with_seed(1).run()

    for tag, vec in sim.partial_states()[0]:
        print(f"  {tag}:")
        for traced in vec.state_distribution():
            print(f"    prob={traced.probability:.3f}, state={traced.state}")

    print("\n  Measurement results:")
    for entry in sim.results[0].entries:
        print(f"    {entry[0]} = {entry[1]}")
