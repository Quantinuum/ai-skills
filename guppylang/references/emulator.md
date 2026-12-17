# Guppy Emulator Facade

## Scope

Installing `guppylang` also installs the open-source Selene runtime that executes Guppy
programs locally. This reference intentionally covers only Guppy's public `.emulator()`
facade.

Use a dedicated Selene skill for simulator plugins, noise/error models, forced
measurement outcomes, detailed trace analysis, runtime/build configuration, performance tuning,
or direct `selene-sim` APIs.

## Basic Usage

```python
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, h, measure

@guppy
def my_circuit() -> None:
    q = qubit()
    h(q)
    output("m", measure(q).read())

# Type-check first when diagnosing source-level errors.
my_circuit.check()

# Run 100 shots with a reproducible random seed.
result = (
    my_circuit.emulator(n_qubits=1)
    .stabilizer_sim()
    .with_seed(42)
    .with_shots(100)
    .run()
)
```

The common Guppy entry point is:

```python
prog.emulator(n_qubits=2, platform="helios")
```

`n_qubits` is required in Guppy 1.2 unless the function declares its expected
qubit count with `@expected_qubits`. The default statevector simulator requires
at least one qubit of capacity even for a purely classical program; use
`n_qubits=1` for those runs. `platform` accepts `"helios"` (default) or `"sol"`.

## Choosing a Basic Simulator

```python
# General circuits, including non-Clifford gates: default statevector simulator
emu = my_circuit.emulator(n_qubits=1)

# Clifford-only circuits: faster stabilizer simulator
emu = my_circuit.emulator(n_qubits=1).stabilizer_sim()
```

The stabilizer simulator rejects non-Clifford rotations at run time. Use the default
simulator if a circuit contains arbitrary-angle rotations or other non-Clifford gates.

## Reading Program Outputs

`output("tag", value)` records classical data for each shot. Read it through the result
returned by `.run()`:

```python
for shot in result.results:
    print(shot)

for shot in result.collated_shots():
    print(shot)  # for example: {'m': [0]}
```

Boolean outputs are represented as integers `0` and `1`. When aggregating results,
filter by the output tag you care about; a shot ended by `exit(msg)` records an exit
entry instead of the program's normal outputs.

## State Snapshots

`state_output()` is a Guppy debug operation for inspecting intermediate quantum states
during local emulation:

```python
from guppylang.std.debug import state_output

@guppy
def debug_circuit() -> None:
    q = qubit()
    h(q)
    state_output("after_h", q)
    output("m", measure(q).read())

snapshots = debug_circuit.emulator(n_qubits=1).with_seed(1).run().partial_states()
```

See `../examples/06_state_output_debugging.py` for Guppy's `PartialVector` accessors.
Use `barrier(q0, q1, ...)` before and after a snapshot when other live qubits
may be entangled with the reported subset. Operations on disjoint qubits can be
reordered; a subsequent measurement on an entangled partner must not cross the
snapshot either. Import `barrier` from `guppylang.std.platform`.
Artifact handling and lower-level simulator configuration remain outside this skill's scope.

## Runtime arguments

`.compile()` requires a no-argument entrypoint, but `.emulator()` can wrap functions
with runtime `bool`, signed `int`, `float`, and one-dimensional fixed-size arrays
of those scalar types. Nested arrays are unsupported.
Pass values by parameter name; the same values apply to every shot:

```python
@guppy
def bit_program(flip: bool) -> None:
    q = qubit()
    if flip:
        x(q)  # import x from guppylang.std.quantum
    output("bit", measure(q).read())

emu = bit_program.emulator(n_qubits=1)
result = emu.with_shots(10).run(flip=True)
result = emu.run_per_shot([{"flip": False}, {"flip": True}])
```

Do not pass qubits, `nat`, `angle`, strings, structs, or generic type arguments as
runtime inputs. Use classical scalar parameters to construct such values in the
program where appropriate. `run_per_shot()` takes one argument mapping per shot;
if `with_shots(n)` is also set, the count must match. It cannot be combined with
nondefault shot offsets/increments. Missing, extra, or wrongly typed arguments
raise entrypoint-argument errors before simulation.

## Seeding

The QIS compiler/runtime seeding behavior changed in Guppy 1.1. For older
seeding behavior, use `emu.with_seed(42, mode="legacy")`; otherwise the default is
`mode="default"`. Record the seed, mode, simulator, compiler, and runtime versions
for reproducibility. Do not preserve a stale exact histogram just because its seed
is unchanged; verify deterministic invariants and appropriate distributions.

## Public analysis APIs

Collect analysis explicitly before running:

```python
result = (
    my_circuit.emulator(n_qubits=1)
    .with_trace()
    .with_metrics()
    .with_shots(2)
    .run()
)
traces = result.traces()      # one Trace per started shot
circuits = result.circuits()  # pytket circuits extracted from those traces
metrics = result.metrics()   # one ShotMetrics per started shot
```

Calling these accessors without enabling the corresponding collection raises
`RuntimeError`. `circuits()` uses trace collection and requires `pytket`. Circuits
represent the **executed, compiled gate stream**, typically the emulation platform's
primitive gates, not necessarily the source-level circuit. Failed-shot analysis may
be empty; do not interpret missing analysis as zero gates or a successful shot.
Detailed event schemas, custom hooks, noise models, and runtime-stage analysis
belong in the dedicated Selene workflow.

## Panic diagnostics

```python
from guppylang.emulator.exceptions import EmulatorError

emu = program.with_minimal_opt().emulator(n_qubits=1, debug_mode=True)
try:
    result = emu.run()
except EmulatorError as exc:
    print(str(exc))            # rendered panic trace when debug information exists
    print(exc.failed_shot_index)
    completed = exc.completed_shots
    failed = exc.failing_shot
```

Debug mode requires minimal optimization **without custom passes**; the default
optimization pipeline causes `EmulatorBuildError`. Python can catch emulator
errors; compiled Guppy still has no `try` / `except`. `exit()` ends a shot, whereas
`panic()` raises an execution error; preserve partial results when reporting it.

## Serialized packages in 1.1.1

```python
from guppylang.emulator import EmulatorBuilder

package = my_circuit.compile()
result = EmulatorBuilder().build(package.to_bytes(), n_qubits=1).run()
```

The builder accepts either a `Package` or serialized HUGR `bytes`. This example
uses a no-argument entrypoint; use the function's `.emulator()` wrapper for runtime
arguments so their schema is retained. Do not manually guess `arg_specs` for an
arbitrary serialized function.

Run [example 18](../examples/18_emulator_diagnostics.py) for these APIs and expected
panic/build failures.

With an explicit `EmulatorBuilder`, select its platform using
`builder.with_platform("sol")`; the function's `platform` argument is ignored when
a builder is supplied. See [example 22](../examples/22_emulator_analysis.py) for
runtime branch analysis.
