# Selene Workflow: Install, Build, Run, Results

## Install

Install the aligned [Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
bundle (`selene-sim==0.3.8`, `selene-core==0.3.4`, `selene-formats==0.2.1`,
`selene-hugr-qis-compiler==0.5.4`, `guppylang==1.2.5`):

```bash
python -m pip install -r selene/requirements.txt   # quantinuum-nexus~=26.2.0 + qir-qis
python -m pip check
```

Requires **CPython 3.12–3.14** (`>=3.12, <3.15`) on Windows, Linux, and macOS
(Python 3.14 is not supported on Intel macOS). Note that `quantinuum-nexus` is
a metadata-only metapackage with no `quantinuum_nexus` Python module — import
`selene_sim`, `guppylang`, and `hugr` directly. (If installing outside the
Nexus platform bundle, install `selene-sim` plus `selene-hugr-qis-compiler` for
HUGR/Guppy inputs; `guppylang>=1.2.1` decoupled its Selene compiler dependency.)

## Two ways to run a Guppy program

### 1. Quick path — guppylang's built-in emulator (Selene under the hood)

```python
sim = main.emulator(n_qubits=3).with_seed(2).with_shots(100)
result = sim.run()   # EmulatorResult(results=[QsysShot(entries=[('c0', 1), ...]), ...])
```

Use for one-liners. For simulator/noise/runtime control, use the direct path.

### 2. Direct path — `selene_sim.build` + `SeleneInstance`

```python
from selene_sim import build, Quest
from hugr.qsystem.result import QsysResult

hugr = main.compile()          # guppy -> HUGR package
runner = build(hugr)           # SeleneInstance (compiled executable)
results = QsysResult(runner.run_shots(Quest(), n_qubits=4, n_shots=100))
```

`build()` also accepts QIR: LLVM IR text (a string), `.ll`/`.bc` files, bitcode
(wrap raw bytes in `from selene_sim import BitcodeString`), or object files. No
HUGR compiler is needed for those, but QIR text, `.ll`, and `BitcodeString` QIR
inputs require the optional `pip install qir-qis` (`selene-sim 0.3.8` converts
`BitcodeString` QIR to QIS automatically when `qir-qis` is installed).

## `SeleneInstance.run_shots` — full signature

```python
runner.run_shots(
    simulator,                        # required: Quest() | Stim() | Coinflip() | ClassicalReplay() | QuantumReplay()
    n_qubits,                         # required: max qubits the program allocates
    n_shots=1,
    error_model=IdealErrorModel(),    # see error-models.md
    runtime=SimpleRuntime(),          # see runtimes.md
    event_hook=NoEventHook(),         # see event-hooks.md
    verbose=False,                    # print diagnostics
    timeout=None,                     # float seconds | timedelta (whole run) | selene_sim.timeout.Timeout | None
                                      #   -> SeleneTimeoutError on expiry; Timeout() allows per_shot/per_result limits
    results_logfile=None,             # pathlib.Path base for suffixed binary worker logs
    random_seed=None,                 # seeds simulator+error model+runtime unless set on them; +1 per shot
    shot_offset=0, shot_increment=1,  # for sharding shots across processes/machines
    n_processes=1,                    # parallel shot execution
    parse_results=True,               # False -> raw tagged stream (see debugging.md)
) -> Iterator[Iterator[TaggedResult]]
```

`runner.run(...)` is the single-shot variant. It has no `n_shots`,
`n_processes`, or `shot_increment` parameter; its positional order also places
`runtime` before `error_model`, so prefer keyword arguments for shared options.

When `results_logfile=Path("out.txt")` is set, Selene writes the raw binary
result stream to one suffixed file per worker, such as
`out.txt.0.1.3.log` for offset 0, increment 1, and 3 shots. The base path itself
is not created. Pass a `pathlib.Path`, not a string.

## Result handling

Wrap the shot iterator in `QsysResult` (or a single shot in `QsysShot`) from
`hugr.qsystem.result`:

```python
from hugr.qsystem.result import QsysResult, QsysShot

res = QsysResult(runner.run_shots(Quest(), n_qubits=4, n_shots=100))
res.collated_counts()   # Counter({(('tag', '0000'),): 58, (('tag', '1111'),): 42})
res.results             # list[QsysShot]; each has .entries = [('tag', value), ...]
```

Entries appear in the order `output("tag", value)` calls execute in the guppy
program; a tag repeated across a loop yields multiple entries per shot, and
`collated_counts()` concatenates same-tag bits into bitstrings.

Determinism: pass `random_seed=` (to the run call or a plugin) to make runs
reproducible; the per-shot seed increments by 1.

## Guppylang v1 warning (docs-site examples are stale)

The [Selene simulation guide](https://docs.quantinuum.com/selene/user_guide/simulation.html)
shows v0.x guppy idioms. On guppylang >= 1.0:
- `measure(q)` returns a lazy `Measurement`, not `bool` — call `.read()`:
  `output("c", measure(q).read())`.
- `result(...)` was renamed `output(...)`; `state_result(...)` -> `state_output(...)`.
- Compile with `main.compile()`, not `guppy.compile(main)`.

Selene-side APIs (`build`, `run_shots`, plugins) are unchanged. See the
guppylang skill for language details.
