"""
N-qubit GHZ and Graph State Preparation
========================================
Source: https://docs.quantinuum.com/guppy/guppylang/examples/ghz_and_graph.html

Demonstrates:
- Generic functions with guppy.nat_var for polymorphic array sizes
- Implicit capture of Python constants and networkx edge lists
- Factory functions that return parameterized GuppyFunctionDefinition
- Stabilizer simulation through Guppy's emulator facade
- collect_measurements() to turn an array of lazy Measurements into an array of bools
"""

from collections import Counter

import networkx as nx
from guppylang.defs import GuppyFunctionDefinition
from guppylang.emulator import EmulatorResult
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, cx, cz, h, measure_array, qubit

from guppylang import guppy

# ── GHZ State ──────────────────────────────────────────────────────────────────

# Declare generic variable for array size polymorphism
n = guppy.nat_var("n")


@guppy
def build_ghz_state(q: array[qubit, n]) -> None:
    """Prepare a GHZ state on an array of qubits (generic over size n)."""
    h(q[0])
    for i in range(n - 1):
        cx(q[i], q[i + 1])


def build_ghz_prog(n_qb: int) -> GuppyFunctionDefinition:
    """Factory: build a Guppy entrypoint that prepares and measures
    an n_qb-qubit GHZ state."""

    @guppy
    def main() -> None:
        q = array(qubit() for _ in range(n_qb))
        build_ghz_state(q)
        output("c", collect_measurements(measure_array(q)))

    return main


# ── Graph State ────────────────────────────────────────────────────────────────

def build_graph_state(graph: nx.Graph) -> GuppyFunctionDefinition:
    """Factory: build a Guppy entrypoint that prepares a graph state
    from an arbitrary networkx graph."""
    edges = list(graph.edges)
    n_qb = graph.number_of_nodes()

    @guppy
    def main() -> None:
        qs = array(qubit() for _ in range(n_qb))
        for i in range(len(qs)):
            h(qs[i])
        for i, j in edges:
            cz(qs[i], qs[j])
        output("c", collect_measurements(measure_array(qs)))

    return main


# ── Utility ────────────────────────────────────────────────────────────────────

def get_counts(shots: EmulatorResult) -> Counter[str]:
    """Convert emulator results into bitstring counts."""
    counter_list = []
    for shot in shots:
        for e in shot:
            bitstring = "".join(str(k) for k in e[1])
            counter_list.append(bitstring)
    return Counter(counter_list)


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # 6-qubit GHZ: expect 50/50 |000000⟩ and |111111⟩
    print("=== 6-qubit GHZ State ===")
    ghz_prog = build_ghz_prog(6)
    shots = ghz_prog.emulator(n_qubits=6).stabilizer_sim().with_seed(2).with_shots(100).run()
    print(get_counts(shots))

    # K3 graph state: expect uniform distribution over 8 bitstrings
    print("\n=== K3 Graph State ===")
    k3_graph = nx.complete_graph(3)
    graph_prog = build_graph_state(k3_graph)
    shots = graph_prog.emulator(n_qubits=3).stabilizer_sim().with_seed(2).with_shots(100).run()
    print(sorted(get_counts(shots).items()))
