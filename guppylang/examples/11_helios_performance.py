"""
Helios Performance Patterns
===========================
Source: https://docs.quantinuum.com/systems/trainings/helios/getting_started/helios_performance_maximization.html

Real Quantinuum Helios hardware uses a real-time decision engine (not a static
schedule), so the *structure* of a Guppy program changes how fast a shot runs.
This script demonstrates the four hand-optimizations from the Helios guide, each
as type-checked @guppy functions, plus a couple of Guppy emulator runs:

  A. Deferred measurement    — collect measurements, then process results (~90% faster)
  B. Barrier + reset         — delay ancilla initialization to cut idle decoherence
  C. Loop reordering         — iterations outer, qubit-pairs inner (~25% faster)
  D. Safe allocation         — maybe_qubit() -> Option[qubit] with panic() on failure

The automatic runtime optimizations (1-qubit gate squashing, transport batching,
dynamic qubit reuse) need no code from the user and are not shown here.
"""

from guppylang.std.builtins import array, comptime, output, panic
from guppylang.std.platform import barrier
from guppylang.std.qsystem.helios import measure_leaked, zz_max
from guppylang.std.quantum import (
    collect_measurements,
    cx,
    h,
    maybe_qubit,
    measure,
    measure_array,
    qubit,
    reset,
)

from guppylang import guppy

N_QB = 16
N_QA = 4
N_LOOPS = 20


# ─────────────────────────────────────────────────────────────────────────────
# Pattern A — Deferred measurement (request all measurements, then process)
# ─────────────────────────────────────────────────────────────────────────────
@guppy
def deferred_measurement() -> None:
    """Collect measure_leaked() results into an array first, process afterward.

    Measurements are lazy in v1: `measure`/`measure_leaked` hand back a handle and
    only `.read()` blocks. Collecting first and reading later is what lets the
    runtime batch the primitives. If you don't need leakage detection, the whole
    pattern is one call: `collect_measurements(measure_array(qs))`.
    """
    qs = array(qubit() for _ in range(N_QB))

    for i in range(comptime(N_QB // 2)):
        h(qs[i * 2])
        cx(qs[i * 2], qs[i * 2 + 1])

    # Request all measurements first — enables parallelization of the primitives.
    measurements = array(measure_leaked(q) for q in qs)

    # Process the (leakage-aware) outcomes in a separate pass.
    for m in measurements:
        if m.is_leaked():
            m.discard()
            output("c", 2)
        else:
            output("c", m.to_result().unwrap())


# ─────────────────────────────────────────────────────────────────────────────
# Pattern B — Barrier + reset (delayed ancilla initialization)
# ─────────────────────────────────────────────────────────────────────────────
@guppy
def even_layer(qs: array[qubit, N_QB]) -> None:
    for i in range(N_QB):
        if i % 2:
            continue
        zz_max(qs[i], qs[i + 1])


@guppy
def odd_layer(qs: array[qubit, N_QB]) -> None:
    for i in range(comptime(N_QB - 1)):
        if not i % 2:
            continue
        zz_max(qs[i], qs[i + 1])


@guppy
def ancilla_layer(
    qs: array[qubit, N_QB],
    qa: array[qubit, N_QA],
) -> None:
    for i in range(N_QA):
        zz_max(qs[2 * i], qa[i])


@guppy
def barrier_reset() -> None:
    """Run the data layers, then barrier + reset ancillas right before first use."""
    qs = array(qubit() for _ in range(N_QB))
    qa = array(qubit() for _ in range(N_QA))

    for _ in range(N_LOOPS):
        even_layer(qs)
        odd_layer(qs)

    barrier(qs, qa)

    for i in range(N_QA):
        reset(qa[i])

    ancilla_layer(qs, qa)

    output("a", collect_measurements(measure_array(qa)))
    output("c", collect_measurements(measure_array(qs)))


# ─────────────────────────────────────────────────────────────────────────────
# Pattern C — Loop reordering (iterations outer, qubit-pairs inner)
# ─────────────────────────────────────────────────────────────────────────────
N_LOOPS_C = 200
N_QB_C = 36


@guppy
def loop_ordering_optimized() -> None:
    """One CX per pair per iteration, exposing cross-pair parallelism each layer."""
    qs = array(qubit() for _ in range(N_QB_C))

    for _ in range(N_LOOPS_C):
        for i in range(comptime(N_QB_C // 2)):
            cx(qs[i * 2], qs[i * 2 + 1])

    output("c", collect_measurements(measure_array(qs)))


# ─────────────────────────────────────────────────────────────────────────────
# Pattern D — Safe qubit allocation with maybe_qubit()
# ─────────────────────────────────────────────────────────────────────────────
@guppy
def safe_allocation() -> None:
    """Allocate with maybe_qubit(); panic() if the device is out of qubits."""
    q0 = qubit()
    mq = maybe_qubit()

    if mq.is_nothing():
        panic("No more qubits available to allocate.")

    q = mq.unwrap()

    h(q)
    m = measure(q).read()
    h(q0)
    c = measure(q0).read()

    output("m", m)
    output("c", c)


if __name__ == "__main__":
    # 1. Type-check every pattern (this is what proves linear-type + API correctness).
    for fn in (
        deferred_measurement,
        even_layer,
        odd_layer,
        ancilla_layer,
        barrier_reset,
        loop_ordering_optimized,
        safe_allocation,
    ):
        fn.check()
    print("All Helios-pattern functions pass guppylang type-checking.\n")

    # 2. Emulate a subset through Guppy's facade to show they actually run.
    #    loop_ordering_optimized is pure-Clifford (CX only) -> fast stabilizer sim.
    print("=== Pattern C: loop_ordering_optimized (36 qubits, stabilizer sim) ===")
    sim_c = (
        loop_ordering_optimized.emulator(n_qubits=N_QB_C)
        .stabilizer_sim()
        .with_seed(7)
        .with_shots(20)
    )
    shots_c = sim_c.run().collated_shots()
    print(f"ran {len(shots_c)} shots; first shot 'c' register = {shots_c[0]['c']}\n")

    # safe_allocation uses only h + measure -> small statevector sim.
    print("=== Pattern D: safe_allocation (2 qubits, statevector sim) ===")
    sim_d = safe_allocation.emulator(n_qubits=2).with_seed(7).with_shots(20)
    shots_d = sim_d.run().collated_shots()
    print(f"ran {len(shots_d)} shots; first shot = {shots_d[0]}\n")

    print("Deferred measurement (A) and barrier+reset (B) are type-checked above;")
    print("see references/helios_performance.md for the before/after comparison.")
