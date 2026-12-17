"""Simulation logs: TraceStore + CircuitExtractor + MetricStore via MultiEventHook.

TraceStore collects structured `selene-formats` traces per shot, and
CircuitExtractor(trace_store=...) builds per-shot `pytket.Circuit` and
instruction views on top of it (including which measurement-dependent branch
ran). MetricStore collects per-shot gate counts and runtime statistics. Also
shows SoftRZRuntime eliding rz operations.

Requires: pip install -r selene/requirements.txt
"""

from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import h, measure, qubit, rz
from guppylang.std.angles import pi


@guppy
def branchy() -> None:
    q0 = qubit()
    h(q0)
    rz(q0, pi / 4)
    c0 = measure(q0).read()
    output("c0", c0)
    if c0:
        q1 = qubit()
        h(q1)
        output("c1", measure(q1).read())


from hugr.qsystem.result import QsysResult
from selene_sim import (
    CircuitExtractor,
    Coinflip,
    MetricStore,
    MultiEventHook,
    SoftRZRuntime,
    TraceStore,
    build,
)

runner = build(branchy.compile())

trace_store = TraceStore()
extractor = CircuitExtractor(trace_store=trace_store)
metrics = MetricStore()

# Hooks fill up as shots are consumed -- wrap/iterate the run first.
res = QsysResult(
    runner.run_shots(
        Coinflip(),
        n_qubits=2,
        n_shots=4,
        random_seed=11,
        event_hook=MultiEventHook([extractor, metrics]),
    )
)
print("results:", [s.entries for s in res.results])

# Per-shot instruction traces: branch-dependent ops appear only where taken
for i, shot in enumerate(extractor.shots):
    print(f"\n--- shot {i} trace ---")
    shot.dump()  # detailed log: Reset/Rxy/Rz/MeasureRequest, USER vs OPTIMISER
    user_circ = shot.get_user_circuit()  # pytket.Circuit (pytket ships with quantinuum-nexus)
    user_events = trace_store.shots[i].get_trace().get_user_program_trace().events
    print(f"  pytket commands={user_circ.n_gates}, selene-formats user events={len(user_events)}")

# Per-shot metrics: {category: {metric: value}}
print("\nshot 0 metrics:")
for category, values in metrics.shots[0].items():
    print(f"  {category}: {values}")

# SoftRZRuntime elides physical rz: compare post-runtime metrics
metrics_soft = MetricStore()
QsysResult(
    runner.run_shots(
        Coinflip(),
        n_qubits=2,
        n_shots=1,
        random_seed=11,
        runtime=SoftRZRuntime(),
        event_hook=metrics_soft,
    )
)
print("\nwith SoftRZRuntime, shot 0 metrics:")
for category, values in metrics_soft.shots[0].items():
    print(f"  {category}: {values}")
