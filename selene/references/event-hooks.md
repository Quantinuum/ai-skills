# Simulation Logs: Event Hooks (TraceStore, CircuitExtractor, MetricStore, MeasurementExtractor)

Event hooks make Selene emit extra information into the result stream and
collect it Python-side. Pass one via `event_hook=` on `run`/`run_shots`;
combine several with `MultiEventHook`. Import directly with
`from selene_sim import ...` (do not write `import selene_sim.event_hooks as eh`,
because `selene_sim.event_hooks` is shadowed on the top-level module).

**Consume the shot iterator before reading a hook** — hooks populate as shots
stream. `NoEventHook()` is the default (no extra output).

```python
from selene_sim import CircuitExtractor, MetricStore, MultiEventHook, TraceStore

trace_store = TraceStore()
extractor = CircuitExtractor(trace_store=trace_store)  # shares trace_store without duplicating collection
metrics = MetricStore()
res = QsysResult(runner.run_shots(
    Quest(), n_qubits=4, n_shots=100,
    event_hook=MultiEventHook([extractor, metrics]),
))
```

> **Important (`MultiEventHook` short-circuiting):** `MultiEventHook` defaults to
> `short_circuit=True`. Never pass `[TraceStore(), CircuitExtractor()]` as separate
> entries — `TraceStore` consumes every trace record first and leaves
> `CircuitExtractor.shots` empty. Always wrap `CircuitExtractor(trace_store=trace_store)`.

## TraceStore — structured `selene-formats` trace (`0.3.8+`)

`TraceStore` collects raw instruction-log records per shot and parses them into
structured `selene_formats.trace.Trace` Pydantic models (`selene-formats 0.2.1`):

- `trace_store.shots` — list of `ShotTrace` objects (one per shot)
- `shot_trace.iter_records()` / `shot_trace.iter_events()` — stream raw log records or parsed events
- `trace = shot_trace.get_trace()` — `selene_formats.trace.Trace` with stage filters (each returns a filtered `Trace` model; access `.events` to iterate or take `len(...)`):
  - `trace.get_user_program_trace().events`
  - `trace.get_runtime_trace().events`
  - `trace.get_error_model_trace().events`
  - `trace.get_simulator_trace().events`
  - `trace.events` and `trace.model_dump_json()`

Passing `CircuitExtractor(trace_store=trace_store)` wraps `TraceStore` directly
so both `trace_store.shots[i].get_trace()` and `extractor.shots[i]` work from a
single hook registration.

## CircuitExtractor — per-shot circuit/instruction traces

Records the circuit actually instantiated in each shot, including
branch-dependent operations chosen by runtime control flow. Perfect for
verifying that a measurement-conditioned program branches as intended.

- `extractor.shots` — list (one entry per shot) of `ShotInstructions`
- `shot.get_user_circuit()` — the user-facing circuit as a `pytket.Circuit`
  (requires `pip install pytket`)
- `shot.dump()` — print a detailed structural log: `Reset`, `Rxy`, `Rz`,
  `MeasureRequest`, qubit alloc/free, each attributed `USER` vs `OPTIMISER`
- `shot.get_optimiser_output()`, `shot.get_error_model_input()`,
  `shot.get_error_model_output()`, `shot.get_simulator_output()` — stage-by-stage
  instruction lists (as dicts)
- `shot.get_trace()` — timeline trace object

```python
for i, shot in enumerate(extractor.shots):
    print(f"shot {i}:")
    shot.dump()
```

## MetricStore — gate counts and runtime statistics

`metrics.shots` is a list of per-shot dicts: `{category: {metric: value}}`.
Observed categories/keys (custom plugin metrics land here too):

- `emulator`: `shot_number`
- `user_program`: `qalloc_count`, `qfree_count`, `reset_count`,
  `measure_request_count`, `measure_leaked_request_count`,
  `measure_read_count`, `rxy_count`, `rzz_count`, `rz_count`,
  `global_barrier_count`, `local_barrier_count`, `max_allocated`,
  `currently_allocated`
- `post_runtime`: `{custom_op,measure,measure_leaked,reset,rxy,rz,rzz}_batch_count`
  and `..._individual_count`, plus `total_duration_ns` (uses the runtime's
  `duration_ns_*` settings)
- `simulator`: plugin-specific (e.g. Coinflip reports `observed_bias`)

```python
for i, shot_metrics in enumerate(metrics.shots):
    for category, values in shot_metrics.items():
        print(i, category, values)
```

Use to confirm optimizations, e.g. `SoftRZRuntime` shows user `rz` counts but
zero post-runtime `rz` operations.

## MeasurementExtractor — raw measurement log

Complete log of every measurement in program order, independent of `output()`
calls. `log_entries` holds per-shot lists of `MeasLogEntry(is_meas_leaked,
qbid, result_value)`; the hook itself is iterable/indexable by shot.

```python
from selene_sim import MeasurementExtractor
meas = MeasurementExtractor()
# ... run with event_hook=meas ...
for entry in meas[0]:          # shot 0
    print(entry.qbid, entry.result_value, entry.is_meas_leaked)
```
