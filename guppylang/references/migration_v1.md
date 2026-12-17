# Migrating Guppy Code from v0.x to v1.0

Official guide: https://docs.quantinuum.com/guppy/v1_migration.html

This skill targets **Guppy 1.2**; see [guppy_1_2.md](guppy_1_2.md)
for current additions and sources. The behavior below must be
verified against the installed package, not just read from the changelog — several
breaks (notably the moved `barrier`) are not in the published migration guide.

Guppy v1 requires **Python 3.12+** (3.10 and 3.11 support was dropped).

---

## Quick triage: the five things that break most code

| # | Symptom | Fix |
|---|---------|-----|
| 1 | `Values of type 'Measurement' cannot be passed to 'output' directly` | `measure(q)` → `measure(q).read()` |
| 2 | `Unsupported Python value ... <class 'function'>` for `barrier` inside Guppy, or a descriptive `ImportError` when its old shim is called from Python | import `barrier` from `guppylang.std.platform` |
| 3 | Type mismatch assigning/returning a measurement | `.read()` it before assigning to a `bool` |
| 4 | Struct value "used more than once" | borrow the mutable value, or use `frozen=True` when immutable copyable values are intended |
| 5 | A `Callable`-parameter function becomes generic and cannot compile directly | use `Function` from `guppylang.std.builtins` |

---

## 1. Measurements are lazy — `measure()` returns `Measurement`, not `bool`

This is the single biggest change. `measure()` and `project_z()` now return a
`Measurement` handle. The measurement is *requested* immediately but the classical
outcome only materializes when you call `.read()`, which **blocks** until it is
available. That laziness is what lets the runtime batch measurement primitives.

```python
# v0.x
outcome = measure(q)
result("m", outcome)

# v1.0
outcome = measure(q).read()
output("m", outcome)
```

### Exactly where the implicit conversion still works

`Measurement.__bool__` is defined (it calls `.read()`), so a bare measurement is still
accepted in a **boolean context**:

```python
if measure(q):          # works — __bool__ calls .read()
    x(q2)
```

But it fails everywhere else:

```python
b: bool = measure(q)            # FAILS — type mismatch
return measure(q)               # FAILS from a `-> bool` function
output("m", measure(q))         # FAILS — Measurement not accepted
measure(q0) and measure(q1)     # FAILS if q1 is owned: false branch leaves q1 unconsumed
```

**Recommendation: always write `.read()` explicitly**, including inside `if`. Relying on
`__bool__` produces code that breaks the moment you refactor the condition into a
variable, and it hides where the blocking read happens.

### `measure_array` returns an array of `Measurement`

```python
# v0.x
bits = measure_array(qs)          # array[bool, n]
result("c", bits)

# v1.0
bits = collect_measurements(measure_array(qs))   # array[bool, n]
output("c", bits)
```

`collect_measurements` is importable from either `guppylang.std.quantum` or
`guppylang.std.qsystem.helios`; it is exactly `array(m.read() for m in measurements)`.

> **Deprecation warning:** `guppylang.std.qsystem` is a deprecated alias for
> `guppylang.std.qsystem.helios`. Import from that module directly.

### Deferred measurement (the performance idiom)

Because reads block, request every measurement first and read afterwards:

```python
@guppy
def deferred(qs: array[qubit, N] @owned) -> None:
    ms = array(measure(q) for q in qs)   # request all — no blocking yet
    for m in ms:
        output("m", m.read())            # now block, one at a time
```

`guppylang.std.qsystem.helios` also provides explicit `lazy_measure`,
`lazy_measure_array`, `lazy_measure_and_reset`, and `lazy_measure_and_reset_array`.

Note the array must be **owned** to be consumed this way. Iterating `for q in qs` over an
owned array works; `measure(qs[i])` on a borrowed array does not (that restriction
predates v1).

---

## 2. Moved symbols — old imports raise `ImportError` at runtime

`guppylang.std.builtins` keeps a shim for each moved name that raises a descriptive
`ImportError` when used. These are **not** in the official migration guide.

| Symbol | Was | Now |
|--------|-----|-----|
| `barrier` | `guppylang.std.builtins` | `guppylang.std.platform` |
| `mem_swap` | `guppylang.std.builtins` | `guppylang.std.mem` |
| `bytecast_float_to_nat`, `bytecast_nat_to_float` | `guppylang.std.builtins` | `guppylang.std.num` |
| `ArrayIter`, `FrozenarrayIter` | `guppylang.std.builtins` | `guppylang.std.array` |
| `Range`, `SizedIter` | `guppylang.std.builtins` | `guppylang.std.iter` |

```python
# v0.x
from guppylang.std.builtins import array, barrier, panic

# v1.0
from guppylang.std.builtins import array, panic
from guppylang.std.platform import barrier
```

`exit`, `panic`, `output`, and `result` are all still importable from
`guppylang.std.builtins` (they also live in `guppylang.std.platform`).

---

## 3. `result()` → `output()`, `state_result()` → `state_output()`

```python
# v0.x
from guppylang.std.builtins import result
from guppylang.std.debug import state_result
result("tag", value)
state_result("snapshot", q)

# v1.0
from guppylang.std.builtins import output
from guppylang.std.debug import state_output
output("tag", value)
state_output("snapshot", q)
```

`result` is currently an **alias for the same object** as `output` (not a shim that
warns), so old code keeps working and a test run will not flag it. Renaming is therefore
a grep job, not something runtime verification will catch for you — but note that
`result(...)` still rejects a raw `Measurement`, so change 1 above bites regardless.

---

## 4. Structs are mutable and affine by default

In v0.x structs were immutable. In v1 a plain `@guppy.struct` is **mutable** — field
assignment is allowed. The official guide additionally describes mutable structs as
*affine* (used at most once, no implicit copying).

```python
# v0.x behaviour, preserved explicitly
@guppy.struct(frozen=True)
class Grid:
    shape: array[int, 2]
```

Mutable structs move on assignment even when every field is a scalar. Code
that relied on implicit copying of immutable v0 structs must choose its intended
semantics: keep a mutable value and borrow it, or use `frozen=True` for an immutable
value whose fields permit copying. A frozen struct containing an array or qubit
remains non-copyable. Repeated borrowing does not imply copying is allowed.
See [current struct guidance](types_and_data.md#borrowing-moving-and-immutable-value-semantics).

---

## 5. `Callable` → `Function`

In v1, `Callable` is a Guppy protocol. Using it introduces a generic protocol-bound
parameter; use `Function` when the function must have a concrete callable type and be
compiled directly.

```python
# v0.x
from typing import Callable
@guppy
def prepare(unitary: Callable[[array[qubit, N]], None]) -> None: ...

# v1.0
from guppylang.std.builtins import Function
@guppy
def prepare(unitary: Function[[array[qubit, N]], None]) -> None: ...
```

---

## 6. Library API

```python
# v0.x
lib = guppy.library(func1, func2)

@guppy(link_name="my.symbol")
def f() -> None: ...

# v1.0
from guppylang.library import GuppyLibrary
lib = GuppyLibrary.from_members(func1, func2)

@guppy
@link_name("my.symbol")
def f() -> None: ...
```

---

## 7. Other standard-library changes

- `quantum_functional` module removed — use `guppylang.std.quantum.functional`.
- `Stack`, `Queue`, `PriorityQueue` container fields are now private.
- `measure_leaked` returns `MaybeLeaked`, whose `.to_result()` yields `Option[bool]`
  holding a **plain bool** — do not call `.read()` on it:

  ```python
  for m in array(measure_leaked(q) for q in qs):
      res = m.to_result()          # consumes m; Option[bool]
      if res.is_nothing():
          output("leaked", True)
      else:
          output("bit", res.unwrap())
  ```

  `MaybeLeaked` holds a non-droppable future, so **every branch must consume it** via
  `.to_result()` or `.discard()`. Calling only `.is_leaked()` (which borrows) leaves it
  un-consumed and fails with a drop violation.

---

## 8. Emulator

The basic builder chain is unchanged, and `.collated_shots()` still exists. Two additions:
`n_qubits` is now optional, and there is a `platform` argument (`"helios"` or `"sol"`).

```python
res = prog.emulator(n_qubits=2).stabilizer_sim().with_seed(1).with_shots(100).run()
```

See `emulator.md` for the minimal Guppy-facing workflow.

---

## Mechanical migration recipe

Run these in order against the target codebase.

1. **Check the interpreter**: Guppy v1 and Nexus Developer Platform v26.2
   require CPython 3.12–3.14 (`>=3.12, <3.15`; Python 3.14 is not supported on
   Intel macOS or `x86_64` Rosetta on Apple Silicon).

   ```bash
   python -c "import sys; print(sys.version)"
   ```

2. **Install the Platform v26.2 Guppy package set** (avoid unpinned
   `pip install -U guppylang`, which can pull an out-of-band release
   incompatible with Platform v26.2):

   ```bash
   python -m pip install -r guppylang/requirements.txt
   ```

3. **Find the moved imports** (the compatibility shims fail during Guppy checking or
   when called from Python):

   ```bash
   grep -rn "from guppylang.std.builtins import.*\(barrier\|mem_swap\|bytecast\|ArrayIter\|FrozenarrayIter\|Range\|SizedIter\)" .
   ```

4. **Rename the recording functions**:

   ```bash
   grep -rn "\bresult(\|state_result\b" .
   ```

5. **Find every measurement site** — this is the bulk of the work:

   ```bash
   grep -rn "measure(\|measure_array(\|project_z(" .
   ```

   Add `.read()` where a bool is wanted; wrap `measure_array(...)` in
   `collect_measurements(...)`.

6. **Find higher-order signatures** using `Callable`, and the library API:

   ```bash
   grep -rn "Callable\[\|guppy.library(\|link_name=" .
   ```

7. **Type-check everything.** The compiler is the real migration tool — its errors name
   the exact fix (the `output` error even suggests `.read()`). Call `.check()` on every
   `@guppy` definition, or just run your programs:

   ```bash
   python your_program.py
   ```

8. **Audit structs** flagged by "used more than once" errors and add `frozen=True` where
   the struct is a read-repeatedly value.

A clean run is necessary but not sufficient: because `result` is a live alias for
`output`, step 4 will not fail at runtime. Finish the greps even when the tests pass.
