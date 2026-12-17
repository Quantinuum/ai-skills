# Debugging Selene Runs: Panics, Hangs, Timeouts, State Inspection

## Panic codes and common causes

Fatal program and plugin failures surface as `SelenePanicError`; inspect its
`.code` and `.message`. The code depends on where the failure originated:

- `#1001`: an explicit Guppy `panic()` and some compiler-inserted checks, such
  as bounds checks on arrays of copyable values.
- `#1002`: runtime access or borrow failures involving non-copyable values such
  as qubits.
- `#100001`: a simulator or other plugin callback failed. The message names the
  callback, for example `Simulator: shot_start failed`.

| Message | Cause | Fix |
|---|---|---|
| `Panic (#1002): Index out of bounds` | Array index outside `[0, size-1]`: off-by-one loop bounds, undersized array, unvalidated dynamic index. Classic: `j = n + 1` inside `for n in range(comptime(N))` touching `q[j]` | loop `range(comptime(N - 1))`, or validate the index |
| `Panic (#1002): Array element is already borrowed` | Index aliasing: two index variables resolve to the same qubit, e.g. `cx(q[i], q[j])` with `i == j` (no-cloning violation) | ensure distinct indices before 2-qubit ops |
| `Panic (#100001): Simulator: shot_start failed` with `ClassicalReplay` | fewer measurement lists than requested shots | provide exactly one inner list per shot |
| `Panic (#100001): Simulator: shot_end failed` with `ClassicalReplay` | the shot finished before consuming every prescribed outcome | make the inner list exactly match the measurements on that branch |

## `panic()` vs `exit()` in guppy code

- `panic(msg)` — aborts the entire run; **no further shots execute**. Use for
  invariant violations that poison everything.
- `exit(msg, code)` — ends only the current shot; subsequent shots continue.
  Use for postselection/retry ("discard this shot").

## Catching per-shot errors without crashing the batch

With default `parse_results=True`, a panic raises when the shot is consumed.
To keep all completed shots *and* capture the error — the pre-cloud-submission
check recommended by the [Selene docs](https://docs.quantinuum.com/selene/) —
run unparsed and post-process:

```python
import datetime
from selene_sim.result_handling.parse_shot import postprocess_unparsed_stream

raw = runner.run_shots(Quest(), n_qubits=4, n_shots=100,
                       parse_results=False,
                       timeout=datetime.timedelta(seconds=10))
results, exception = postprocess_unparsed_stream(raw)
# results:  list of shots; each a list of raw tagged pairs like ('USER:BOOL:c0', 1)
# exception: None | SelenePanicError | SeleneTimeoutError | ...
```

Raw tags: user outputs appear as `('USER:BOOL:tag', 0|1)`, `USER:INT:...`, etc.;
an `exit()` shot ends with `('EXIT:INT:<message>', code)`.

## Timeouts (hangs, unbounded loops)

A guppy `while` loop whose condition never becomes false (e.g.
repeat-until-success that can never succeed) hangs the run. Guard with
`timeout=` on `run`/`run_shots`: a float = seconds, or a `datetime.timedelta`,
limiting the **whole run**; on expiry a `SeleneTimeoutError` is raised (or
returned by `postprocess_unparsed_stream`). Completed shots are still available.

For finer limits pass a `Timeout` object instead:

```python
from datetime import timedelta
from selene_sim.timeout import Timeout

timeout = Timeout(
    backend_startup=timedelta(seconds=10),
    per_result=timedelta(seconds=1),
    per_shot=timedelta(seconds=5),
    overall=timedelta(minutes=2),
)   # any field may be None
```

## Exceptions (`selene_sim.exceptions`)

`SeleneBuildError`, `SeleneStartupError`, `SeleneRuntimeError`,
`SelenePanicError` (has `.message`, `.code`), `SeleneTimeoutError`.

## Inspecting the statevector (Quest only)

Tag states inside guppy with `state_output` (guppylang >= 1.0; formerly
`state_result`), then extract per-tag `SeleneQuestState` objects:

```python
# guppy side
from guppylang.std.debug import state_output
state_output("before_measure", q0, q1)   # does not consume qubits

# python side — note parse_results defaults to True; entries carry file refs
from selene_sim import Quest
shot = QsysShot(runner.run(Quest(), n_qubits=2))
states = Quest.extract_states_dict(shot.entries)   # {tag: SeleneQuestState}
state = states["before_measure"]
state.get_dirac_notation()              # [TracedState(probability=1, state=sqrt(2)*|00>/2 + sqrt(2)*|11>/2)]
state.get_single_dirac_notation()       # Dirac expression when the distribution has a single branch
state.get_state_vector_distribution()   # [TracedState(probability=1.0, state=array([0.707, 0, 0, 0.707]))]
state.get_single_state()                # 1D statevector when the distribution has a single branch
state.get_global_state()                # full statevector ordered by `specified_qubits` without normalizing global phase
state.get_density_matrix()              # numpy matrix
# also: Quest.extract_states(...) -> iterator of (tag, state); cleanup=False keeps files
```

## Other diagnostics

- `verbose=True` on `run`/`run_shots` prints build/run diagnostics.
- `results_logfile=Path(...)` records the raw binary result stream. Selene does
  not create the base path itself; it creates one file per worker named
  `<base>.<worker-offset>.<worker-increment>.<worker-count>.log`. Pass a
  `pathlib.Path`, not a string, and do not expect a human-readable text log.
- `event_hook=CircuitExtractor()` shows exactly which branch executed per shot
  (see event-hooks.md).
- `ClassicalReplay`/`QuantumReplay` reproduce a failing branch deterministically
  (see simulators.md).
