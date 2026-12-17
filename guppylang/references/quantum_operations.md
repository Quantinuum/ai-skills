# Quantum Operations Reference

## Qubit Allocation

```python
from guppylang.std.quantum import discard, qubit

@guppy
def allocate() -> None:
    q = qubit()               # Allocate single qubit in |0⟩ state
    q1, q2 = qubit(), qubit() # Allocate multiple
    discard(q)
    discard(q1)
    discard(q2)
```

Qubits are always initialized to the |0⟩ state.

## Single-Qubit Gates

All single-qubit gates **borrow** the qubit (modify in-place, don't consume).

| Gate | Import | Description |
|------|--------|-------------|
| `h(q)` | `quantum` | Hadamard |
| `x(q)` | `quantum` | Pauli-X (NOT) |
| `y(q)` | `quantum` | Pauli-Y |
| `z(q)` | `quantum` | Pauli-Z |
| `s(q)` | `quantum` | S gate (√Z) |
| `sdg(q)` | `quantum` | S-dagger |
| `t(q)` | `quantum` | T gate (fourth-root Z) |
| `tdg(q)` | `quantum` | T-dagger |
| `v(q)` | `quantum` | V gate (√X) |
| `vdg(q)` | `quantum` | V-dagger |
| `rx(q, angle)` | `quantum` | Rotation around X |
| `ry(q, angle)` | `quantum` | Rotation around Y |
| `rz(q, angle)` | `quantum` | Rotation around Z |

```python
from guppylang.std.quantum import h, x, y, z, s, t, rx, rz
from guppylang.std.angles import pi

@guppy
def single_gates(q: qubit) -> None:
    h(q)
    x(q)
    rz(q, pi / 4)
    rx(q, pi / 2)
```

## Multi-Qubit Gates

| Gate | Import | Description |
|------|--------|-------------|
| `cx(control, target)` | `quantum` | CNOT |
| `cy(control, target)` | `quantum` | Controlled-Y |
| `cz(control, target)` | `quantum` | Controlled-Z |
| `ch(control, target)` | `quantum` | Controlled-H |
| `crz(control, target, angle)` | `quantum` | Controlled-Rz |
| `toffoli(c1, c2, target)` | `quantum` | Toffoli (CCX) |

```python
from guppylang.std.quantum import cx, cz, toffoli

@guppy
def multi_gates(q0: qubit, q1: qubit, q2: qubit) -> None:
    cx(q0, q1)          # CNOT
    cz(q0, q1)          # CZ
    toffoli(q0, q1, q2) # Toffoli
```

**Critical:** You CANNOT pass the same qubit as both arguments: `cx(q, q)` is a compile error.

## Measurement (Consuming)

Measurement **consumes** the qubit and requires ownership.

In v1, `measure()` returns a **`Measurement`**, not a `bool`. The measurement is
requested immediately, but the classical outcome only materializes when you call
`.read()`, which blocks until it is available. This laziness is what lets the runtime
batch measurement primitives — see `helios_performance.md`.

```python
from guppylang.std.quantum import measure, measure_array, collect_measurements

@guppy
def measure_demo(q: qubit @owned) -> bool:
    return measure(q).read()  # .read() turns Measurement into bool

@guppy
def measure_all(qs: array[qubit, 5] @owned) -> array[bool, 5]:
    return collect_measurements(measure_array(qs))
```

`measure_array` returns `array[Measurement, n]`; `collect_measurements` reads every
element into an `array[bool, n]`.

`Measurement` values are copyable and droppable in v1. Ignoring one discards only the
classical handle; the measured qubit has already been consumed.

### Where the implicit bool conversion works — and where it doesn't

`Measurement.__bool__` calls `.read()`, so a bare measurement is accepted in a boolean
context but nowhere else:

```python
if measure(q):                  # works (implicit __bool__)
b: bool = measure(q)            # FAILS — type mismatch
return measure(q)               # FAILS from a `-> bool` function
output("m", measure(q))         # FAILS — Measurement not accepted by output
measure(q0) and measure(q1)     # FAILS if q1 is owned: false branch leaves q1 unconsumed
```

**Always write `.read()` explicitly.** It keeps the blocking read visible and survives
refactoring the condition into a variable.

### Deferred measurement

Request everything first, read afterwards:

```python
@guppy
def deferred(qs: array[qubit, n] @owned) -> None:
    ms = array(measure(q) for q in qs)   # request all — nothing blocks yet
    for m in ms:
        output("m", m.read())            # block here
```

`guppylang.std.qsystem.helios` also offers explicit `lazy_measure`,
`lazy_measure_array`, `lazy_measure_and_reset`, and `lazy_measure_and_reset_array`.

`project_z()` follows the same rules: it returns a `Measurement` but leaves the qubit
alive (you still have to discard or measure it).

## Discard (Consuming)

Explicitly discard a qubit without measuring. Required for qubits you don't need.

```python
from guppylang.std.quantum import discard, discard_array

@guppy
def discard_demo() -> None:
    q = qubit()
    h(q)
    discard(q)          # Explicitly discard

@guppy
def discard_arr() -> None:
    qs = array(qubit() for _ in range(3))
    discard_array(qs)   # Discard entire array
```

## Reset

The standard `reset(q)` borrows a live qubit, prepares it in |0⟩, and returns `None`.
Use `reset(q)`, without assignment. The functional variant consumes and returns a
qubit: `q = functional.reset(q)`. Neither can recover a qubit consumed by `measure`.

```python
from guppylang.std.quantum import reset

@guppy
def reset_demo() -> None:
    q = qubit()
    x(q)           # q is now |1⟩
    reset(q)       # q is back to |0⟩
    discard(q)
```

## Functional Variants

The `functional` submodule provides gates that **return** the modified qubit
instead of modifying in-place. Useful in expression chains.

```python
from guppylang.std.quantum.functional import h, cx

@guppy
def functional_style() -> None:
    q = h(qubit())              # Allocate + Hadamard in one expression
    q1, q2 = cx(q, qubit())    # CNOT returning both qubits
    measure(q1)
    measure(q2)
```

Functional variants exist for all gates listed above.

## Recording Results

Use `output("tag", value)` to record classical values from quantum measurements.
Supported value types: `int`, `nat`, `float`, `bool`, and arrays of these.

```python
from guppylang.std.builtins import output

@guppy
def record_results() -> None:
    q = qubit()
    h(q)
    outcome = measure(q).read()
    output("my_measurement", outcome)
```

This was called `result()` before v1. The old name still resolves to the same function,
but passing it a raw `Measurement` fails — read the measurement first.

## Debug: State Results (Emulator Only)

```python
from guppylang.std.debug import state_output

@guppy
def debug_state(q: qubit) -> None:
    h(q)
    state_output("after_h", q)  # Snapshot statevector (emulator only)
```

Renamed from `state_result()` in v1. For snapshots of a subset of entangled qubits,
put `barrier(q0, q1, ...)` before and after `state_output` to prevent operations on
other qubits from moving across the snapshot. Import it from `guppylang.std.platform`;
see [emulator.md](emulator.md).

## Qsystem Native Operations

For direct hardware-level operations on Quantinuum Helios, import from
`guppylang.std.qsystem.helios`. The v1 API includes the following result type and
operations used by this skill:

```python
from guppylang.std.qsystem.helios import (
    MaybeLeaked,                  # Result type for leakage-aware measurement
    collect_measurements,         # array[Measurement, n] -> array[bool, n]
    lazy_measure,                 # Explicit equivalent of measure
    lazy_measure_and_reset,       # Explicit equivalent of measure_and_reset
    lazy_measure_and_reset_array, # Equivalent of measure_and_reset_array
    lazy_measure_array,           # Equivalent of measure_array
    measure,                      # Destructive lazy measurement -> Measurement
    measure_and_reset,            # Lazy measurement followed by reset
    measure_and_reset_array,      # Array variant of measure_and_reset
    measure_array,                # Array variant of measure
    measure_leaked,               # Leakage-aware measurement -> MaybeLeaked
    phased_x,                     # Native PhasedX gate
    qfree,                        # Free a qubit resource
    reset,                        # Reset a qubit to |0⟩
    rz,                           # Native Rz gate
    zz_max,                       # Native ZZMax entangling gate
    zz_phase,                     # Native parameterized ZZPhase gate
)
```

All standard measurement operations are already lazy, so each `lazy_*` operation is
equivalent to its corresponding `measure*` operation.

`guppylang.std.qsystem` is a deprecated alias for `guppylang.std.qsystem.helios`.
Import from the Helios module directly. Sol-specific operations live in
`guppylang.std.qsystem.sol`.

### Leakage-aware measurement

`measure_leaked()` returns a `MaybeLeaked`, which holds a **non-droppable** future — every
branch must consume it via `.to_result()` or `.discard()`:

```python
for m in array(measure_leaked(q) for q in qs):
    res = m.to_result()      # consumes m -> Option[bool]
    if res.is_nothing():
        output("leaked", True)
    else:
        output("bit", res.unwrap())   # already a plain bool — no .read()
```

`.is_leaked()` only borrows, so checking it alone leaves the value un-consumed and fails
with a drop violation.
