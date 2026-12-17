"""
Comptime Metaprogramming
=========================
Source: https://docs.quantinuum.com/guppy/language_guide/comptime.html

Demonstrates:
- comptime() expressions to inject Python values at compile time
- @guppy.comptime functions for full Python in circuit generation
- Using external Python libraries (networkx) at compile time
- Generic comptime functions
"""

import networkx as nx
from guppylang.std.builtins import array, comptime, nat, output
from guppylang.std.quantum import collect_measurements, cx, cz, h, measure_array, qubit

from guppylang import guppy

# ── Basic comptime expression ─────────────────────────────────────────────────

N = 20  # Python variable — available at compile time

@guppy
def plus_state() -> array[qubit, comptime(N + 1)]:
    """Create |+⟩^(N+1) using comptime for type-level arithmetic.

    Note: guppy.nat_var can't express n+1, but comptime can.
    """
    qs = array(qubit() for _ in range(comptime(N + 1)))
    for i in range(comptime(N + 1)):
        h(qs[i])
    return qs


# ── Comptime with networkx ────────────────────────────────────────────────────

g = nx.erdos_renyi_graph(n=10, p=0.3, seed=42)

@guppy
def apply_graph_edges(qs: array[qubit, 10]) -> None:
    """Apply CZ gates along edges of a networkx graph.

    The edge list is evaluated at compile time by Python and
    injected as constants into the Guppy program.
    """
    # comptime(list(g.edges)) converts Python data → Guppy constants
    for i, j in comptime(list(g.edges)):
        cz(qs[i], qs[j])


# ── @guppy.comptime function ─────────────────────────────────────────────────

@guppy.comptime
def comptime_ladder[n: nat](qs: array[qubit, n]) -> None:
    """A comptime function has access to full Python features.

    - Slicing, zip, list comprehensions all work
    - print() executes at compile time (useful for debug)
    - The loop is unrolled at compile time
    """
    for q1, q2 in zip(qs[1:], qs[:-1]):
        print("Applying CX between qubits")  # Prints at COMPILE time
        cx(q1, q2)


# ── Entrypoints ───────────────────────────────────────────────────────────────

@guppy
def run_graph_state() -> None:
    """Prepare and measure a graph state using comptime edges."""
    qs = array(qubit() for _ in range(10))
    for i in range(10):
        h(qs[i])
    apply_graph_edges(qs)
    output("bits", collect_measurements(measure_array(qs)))


@guppy
def run_ladder() -> None:
    """Demonstrate a generic comptime CX ladder."""
    qs = array(qubit() for _ in range(4))
    h(qs[0])
    comptime_ladder(qs)
    output("bits", collect_measurements(measure_array(qs)))


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Type-checks
    plus_state.compile_function()
    print("plus_state compiled OK")

    apply_graph_edges.compile_function()
    print("apply_graph_edges compiled OK")

    run_ladder.check()
    print("Generic comptime_ladder checked through run_ladder")

    # Emulate graph state
    print("\n=== Graph State (10 qubits, Erdos-Renyi) ===")
    sim = run_graph_state.emulator(n_qubits=10).stabilizer_sim().with_seed(1).with_shots(10).run()
    for shot in sim.results[:3]:
        print(f"  {shot}")

    # Emulate CX ladder
    print("\n=== 4-qubit CX Ladder ===")
    sim = run_ladder.emulator(n_qubits=4).stabilizer_sim().with_seed(1).with_shots(20).run()
    for shot in sim.results[:5]:
        print(f"  {shot}")
