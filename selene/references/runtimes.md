# Selene Runtimes

The runtime routes quantum operations from the compiled executable to the
simulator, applying any transformations on the way (the error model then sits
between runtime and simulator). Pass via `runtime=` on `run`/`run_shots`.
Both bundled runtimes accept `random_seed=<int>`.

## SimpleRuntime (default)

Executes the program as-is: no Helios-specific features, no ion-transport
calculation. Gates are queued and flushed when a measurement result is
requested — so timing/order observations happen at measurement boundaries.

Optional per-operation durations (ns, default 0) feed timing metrics:

```python
from selene_sim import SimpleRuntime
runtime = SimpleRuntime(
    duration_ns_rxy=0, duration_ns_rzz=0, duration_ns_rz=0, duration_ns_rpp=0,
    duration_ns_measure=0, duration_ns_reset=0, duration_ns_measure_leaked=0,
)
res = QsysResult(runner.run_shots(Quest(), n_qubits=4, n_shots=100, runtime=runtime))
```

## SoftRZRuntime

Elides physical Z rotations by commuting them through RXY gates ("soft RZ"):
same observable behaviour, fewer physical operations — mirrors how Quantinuum
hardware treats RZ. Constructor: same duration parameters (minus rz/rpp) plus
`max_batch_size=1`.

```python
from selene_sim import SoftRZRuntime
res = QsysResult(runner.run_shots(
    Stim(), n_qubits=10, n_shots=20, runtime=SoftRZRuntime()))
```

Verify the elision with `MetricStore`: user-program metrics show `rz` counts
while post-runtime metrics show none (see event-hooks.md).

## Custom runtimes

Runtimes are plugins (`selene_core.Runtime`); example implementation in
`selene-core/examples/runtime` of the repo (https://github.com/Quantinuum/selene).
