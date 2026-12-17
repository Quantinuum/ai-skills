# Imports & Setup Reference

## Installation

Install the aligned [Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
bundle (`guppylang==1.2.5`, `pytket==2.18.5`, `tket==0.15.18`, `selene-sim==0.3.8`):

```bash
python -m pip install "quantinuum-nexus~=26.2.0"
python -m pip check
```

Or install the skill's full example requirements (which adds `networkx` for
`examples/01` and `07`):

```bash
python -m pip install -r guppylang/requirements.txt  # from the repository root
```

Requires **CPython 3.12–3.14** (`>=3.12, <3.15`) on macOS, Linux, and Windows,
except **Python 3.14 is not supported on Intel macOS** (or x86_64 Rosetta on Apple
Silicon).

**Important version & packaging notes:**
- **No `quantinuum_nexus` module:** `quantinuum-nexus` is a metadata-only
  metapackage. Never write `import quantinuum_nexus`; import `guppylang`, `pytket`,
  and `tket` directly.
- **Avoid unpinned `pip install --upgrade guppylang` on Platform v26.2:** PyPI
  already publishes `guppylang 1.3.0+` with breaking compile-time changes (e.g.,
  rejecting array subscript assignment on non-droppable types and enabling `power`
  modifiers not yet matched by Platform v26.2 services). Stick to
  `quantinuum-nexus~=26.2.0` (or `guppylang~=1.2.5` when installing standalone).
- **Standalone compiler vs. emulator dependencies:** Since `guppylang 1.2.1`, core
  `guppylang` decoupled `selene` dependencies from the compiler. Installing
  `quantinuum-nexus~=26.2.0` includes `selene-sim==0.3.8` and
  `selene-hugr-qis-compiler==0.5.4` automatically; a standalone `guppylang~=1.2.5`
  install needs `selene-sim` and `selene-hugr-qis-compiler` added explicitly to
  use `.emulator(...)`. Direct Selene plugin configuration is covered by the
  `selene` skill.

This skill targets **Guppy 1.2.5** on **Nexus Developer Platform v26.2**. See
[guppy_1_2.md](guppy_1_2.md) for `1.2.x` behavior notes, provenance, and validation
commands.

Migrating from v0.x? See `migration_v1.md` in this directory.

Source: https://github.com/Quantinuum/guppylang
Docs: https://docs.quantinuum.com/guppy/

## Core Import

```python
from guppylang import guppy
```

## Standard Library Imports

### Quantum Operations (most common)
```python
from guppylang.std.quantum import (
    qubit,          # Qubit allocator
    h, x, y, z,    # Single-qubit Pauli + Hadamard
    s, sdg,         # S gate and S-dagger
    t, tdg,         # T gate and T-dagger
    v, vdg,         # V gate and V-dagger
    rx, ry, rz,     # Rotation gates (take angle parameter)
    cx, cy, cz,     # Controlled gates
    ch, crz,        # Controlled-H and controlled-Rz
    toffoli,        # Toffoli (CCX)
    maybe_qubit,    # Safe allocation -> Option[qubit] (see helios_performance.md)
    measure,        # Destructive measurement (consumes qubit) -> Measurement, call .read()
    measure_array,  # Measure a whole array -> array[Measurement, n]
    collect_measurements,  # array[Measurement, n] -> array[bool, n] (reads each)
    discard,        # Explicitly discard a qubit
    discard_array,  # Discard an array of qubits
    reset,          # Reset a live qubit to |0⟩ in place
    project_z,      # Project onto Z basis -> Measurement, call .read()
)

# Measurements are LAZY in v1: measure() hands back a handle and .read() blocks
# until the outcome is available. See quantum_operations.md.
```

### Functional Variants (return modified qubit instead of in-place)
```python
from guppylang.std.quantum.functional import (
    h, x, y, z, s, sdg, t, tdg, rx, ry, rz,
    cx, cy, cz, ch, crz, toffoli, reset, project_z,
)
# Usage: q = h(q)  instead of  h(q)
```

### Qsystem Native Operations (Quantinuum H-series / Helios)

> **Deprecation warning:** `guppylang.std.qsystem` is a deprecated alias for
> `guppylang.std.qsystem.helios`. Import from that module directly.

```python
from guppylang.std.qsystem.helios import (
    phased_x,          # PhasedX(angle1, angle2) native 1-qubit gate
    rz,                # Native Rz
    zz_max,            # ZZMax native entangling 2-qubit gate
    zz_phase,          # ZZPhase parameterized 2-qubit gate (takes an angle)
    measure_and_reset, # Measure then reinitialize to |0⟩
    measure_leaked,    # Leakage-aware measurement -> MaybeLeaked
    lazy_measure,      # Explicitly lazy measurement -> Measurement
    lazy_measure_array,
    collect_measurements,  # also exported here
)
```
See `./helios_performance.md` for how these are used to optimize hardware runs.

### Builtins
```python
from guppylang.std.builtins import (
    array,      # Fixed-size array constructor and type
    owned,      # Ownership annotation for function params
    nat,        # Unsigned 64-bit integer type
    output,     # Record classical results: output("tag", value)
    exit,       # End current shot (continue to next)
    panic,      # End execution with error (aborts all shots)
    comptime,   # Compile-time expression marker
    Function,   # Function type for higher-order params (replaces Callable)
    Measurement,  # The lazy measurement handle type
)
```

### Platform Operations

```python
from guppylang.std.platform import barrier
# Scheduling boundary; pair with reset for delayed init (Helios).
```

**`barrier` moved in v1.** The old `guppylang.std.builtins` import still succeeds because
it returns a compatibility shim, but using that shim inside `@guppy` fails during
checking with `Unsupported Python value`. Calling it directly from ordinary Python
raises a descriptive `ImportError`. Do not rely on old shims for the other moved
symbols either: import `mem_swap` from `guppylang.std.mem`, the `bytecast_*` functions
from `guppylang.std.num`, `ArrayIter`/`FrozenarrayIter` from `guppylang.std.array`, and
`Range`/`SizedIter` from `guppylang.std.iter`. See `./migration_v1.md`.

### Option Type (for error handling / partial functions)
```python
from guppylang.std.option import Option, some, nothing
```

### Either Type
```python
from guppylang.std.either import Either, left, right
```

### Result Type (for error handling)
```python
from guppylang.std.err import Result, ok, err
```

### Angles
```python
from guppylang.std.angles import pi
# Used with rotation gates: rx(q, pi), rz(q, pi / 4)
```

### Collections
```python
from guppylang.std.collections import (
    PriorityQueue, Stack,
    empty_priority_queue, empty_stack,
)
```

### Memory Utilities
```python
from guppylang.std.mem import mem_swap, with_owned
```

### Debug
```python
from guppylang.std.debug import state_output
# For inspecting statevector during emulation (renamed from state_result in v1)
```

### Higher-Order Function Type
```python
from guppylang.std.builtins import Function

@guppy
def apply_gate(f: Function[[qubit], None], q: qubit) -> None:
    f(q)
```
Use `Function` for a concrete callable signature. In v1, Python's `Callable` is treated
as a protocol bound, which makes the enclosing function generic and prevents compiling
it directly as a standalone function.

## Generic / Polymorphic Size Variables

```python
n = guppy.nat_var("n")

@guppy
def apply_h_to_all(qs: array[qubit, n]) -> None:
    for i in range(n):
        h(qs[i])
```

## Type-Check, Compile, and Emulate

```python
# Type-check only (no output)
my_func.check()

# Compile to HUGR package (function must take no arguments)
package = my_func.compile()

# Emulate through Guppy's facade (stabilizer simulator)
res = my_func.emulator(n_qubits=2).stabilizer_sim().with_seed(42).run()
res = my_func.emulator(n_qubits=5).stabilizer_sim().with_shots(1000).run()

# Access results
for shot in res.results:
    print(shot)  # QsysShot(entries=[('tag', value), ...])
```

`n_qubits` is required in Guppy 1.2 unless `@expected_qubits` supplies it, and
`emulator()` also accepts `platform="helios"` (default) or `platform="sol"`.
See `emulator.md` for the Guppy-facing workflow.

## Loading pytket Circuits

```python
from pytket import Circuit

circ = Circuit(1)
circ.H(0)
h_func = guppy.load_pytket("h_circ", circ, use_arrays=False)

@guppy
def use_pytket() -> None:
    q = qubit()
    h_func(q)
    output("m", measure(q).read())
```

For the full treatment — `use_arrays` semantics, decomposing unsupported operations, and
converting Qiskit circuits — see `interop_pytket_qiskit.md`.
