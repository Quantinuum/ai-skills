# Modifiers Reference (`control`, `dagger`, `power`)

## Overview

**Modifiers transform a block of quantum operations at compile time.** Instead of
hand-writing a controlled or inverted version of a routine, you wrap the original in a
`with` block and the compiler rewrites the underlying gates for you.

```python
from guppylang.std.builtins import control, dagger

with control(c):     # every gate in the body gains `c` as an extra control
    h(q)

with dagger:         # the body runs in reverse, each gate replaced by its inverse
    s(q)
    h(q)
```

Modifiers work on a single gate, a multi-gate block, or a call to a Guppy function.
They can be nested and combined.

All three modifiers import from `guppylang.std.builtins`:

```python
from guppylang.std.builtins import control, dagger, power
```

## Quick Reference

| Construct | Meaning |
|-----------|---------|
| `with control(c):` | Apply body only when qubit `c` is \|1⟩ |
| `with control(c0, c1):` | Apply body only when **all** listed controls are \|1⟩ |
| `with control(qs):` | `qs: array[qubit, n]` — every element is a control |
| `with dagger:` | Reverse the body and invert each gate (**no parentheses**) |
| `with power(n):` | Repeat the body `n` times — **experimental**, see below |
| `with control(c), dagger:` | Combine modifiers on one line |
| `@guppy(controllable=True)` | Function may be called inside `control` blocks |
| `@guppy(daggerable=True)` | Function may be called inside `dagger` blocks |
| `@guppy(unitary=True)` | Both of the above |
| `Controllable[[A], R]` | Higher-order param: a function usable under `control` |
| `Daggerable[[A], R]` | Higher-order param: a function usable under `dagger` |
| `Unitary[[A], R]` | Higher-order param: usable under both |

## Control

`control` takes one or more qubits, or a single qubit array. The body executes only
when every control is in \|1⟩.

```python
from guppylang import guppy
from guppylang.std.builtins import array, control, nat
from guppylang.std.quantum import qubit, x

@guppy
def c2x(c0: qubit, c1: qubit, target: qubit) -> None:
    with control(c0, c1):
        x(target)          # a Toffoli

@guppy
def cnx[n: nat](controls: array[qubit, n], target: qubit) -> None:
    with control(controls):
        x(target)          # an n-controlled X, generic in n
```

Controls are **borrowed**, not consumed — you still own them after the block.

### Classical control flow inside a control block

Branches and loops are allowed. The classical condition is evaluated *uncontrolled*;
the control is then pushed down onto every quantum operation the branch produces.
These two are equivalent:

```python
@guppy
def control_if(c: qubit, q: qubit, flag: bool) -> None:
    with control(c):
        if flag:
            h(q)
        else:
            x(q)

@guppy
def pushed_control_if(c: qubit, q: qubit, flag: bool) -> None:
    if flag:
        with control(c):
            h(q)
    else:
        with control(c):
            x(q)
```

The same holds for loops — `with control(c): for ...:` equals `for ...: with control(c):`.

### Classical assignments are not controlled

A pure classical assignment inside a `control` block generates no controlled
operation, so it can be hoisted out without changing meaning:

```python
from guppylang.std.angles import angle
from guppylang.std.quantum import rx

@guppy
def control_assignment(c: qubit, q: qubit) -> None:
    with control(c):
        theta = angle(1 / 4)   # not controlled — plain classical work
        rx(q, theta)           # controlled
```

### Forbidden inside `control`

Operations that aren't controllable are rejected: **qubit allocation, measurement,
reset, and discard.** Since `1.2.1`, linearity and qubit-containment checks also
inspect qubits nested inside structs, tuples, and enums.

```python
@guppy
def bad(c: qubit) -> None:
    with control(c):
        q = qubit()      # error
        measure(q)
```

> `Error: Control constraint violation` … *This function cannot be called in a
> controllable context* … *the function allocates qubits, which is not allowed in a
> controllable context.*

## Dagger

`with dagger:` — note there are **no parentheses and no arguments**. The body is
emitted in reverse order with each gate replaced by its inverse:

```python
from guppylang.std.builtins import dagger
from guppylang.std.quantum import h, s

@guppy
def sx_dg(q: qubit) -> None:
    with dagger:
        s(q)
        h(q)
    # emits: h(q); sdg(q)
```

### Forbidden inside `dagger`

Dagger is stricter than control, because reversal has to be statically known:

| Forbidden | Error |
|-----------|-------|
| `if` / `else` branches | `Invalid expression in dagger` |
| `for` / `while` loops | `Invalid expression in dagger` |
| `output()`, `panic()`, `exit()` | `Dagger constraint violation` |
| Allocation / measurement / reset / discard | `Dagger constraint violation` |
| Whole-value structs/tuples mixing quantum and classical fields (`1.2.1+`) | `Dagger constraint violation` |
| Calling an **unflagged** Guppy function | `Dagger constraint violation` |

That last row is the one that surprises people. Unlike `control`, a `dagger` block
requires *every* function it calls — including purely classical helpers — to be
declared `daggerable=True`:

```python
@guppy
def plain_helper(q: qubit) -> None:
    h(q)

@guppy
def broken(q: qubit) -> None:
    with dagger:
        plain_helper(q)     # error: not daggerable
```

> `Error: Dagger constraint violation` … *This function cannot be called in a
> daggerable context*

Fix it by flagging the callee (see [Function flags](#function-flags)).

## Power (experimental)

`with power(n):` repeats the body `n` times. It is gated behind the experimental
feature flag and **fails to compile without it**:

```python
from guppylang.experimental import enable_experimental_features

enable_experimental_features()   # required, else: "`power` modifier is an
                                 # experimental feature"

@guppy
def repeat_h(q: qubit) -> None:
    with power(3):
        h(q)
```

Without the call you get:

> `Error: Experimental feature` … ``` `power` modifier is an experimental feature ```

Because it's experimental, prefer an ordinary `for` loop in production code unless you
specifically need `power` to compose with `control`/`dagger` (which it does:
`with control(c), power(2):` type-checks).

## Combining and nesting

Modifiers stack. Write them on one `with` line or nest them — both work:

```python
@guppy
def combined(c: qubit, q: qubit) -> None:
    with control(c), dagger:
        h(q)
        s(q)

@guppy
def doubly_controlled_inverse(c0: qubit, c1: qubit, q: qubit) -> None:
    with control(c0):
        with dagger:
            with control(c1):
                h(q)
                s(q)
```

Resolution proceeds layer by layer, innermost first.

## Scope rules

A modifier body **can read** variables from the enclosing scope, but **cannot take
ownership** of them. Variables assigned inside a modifier block stay local to that
block — this prevents undefined values escaping when the control condition is false.

## Function flags

Flags on `@guppy` declare what a function is allowed to do, so it can be called from
inside a modifier block:

```python
@guppy(controllable=True)   # callable inside `with control(...)`
def a(q: qubit) -> None: ...

@guppy(daggerable=True)     # callable inside `with dagger:`
def b(q: qubit) -> None: ...

@guppy(unitary=True)        # both — callable inside either, and inside combinations
def c(q: qubit) -> None: ...
```

Flags are **checked when the definition is checked or compiled**, not only when
a modified call executes. Declaring a flag
your body violates is a compile error where the offending statement is:

```python
@guppy(controllable=True)
def flagged_allocation() -> None:
    q = qubit()      # error: Control constraint violation — allocation
    measure(q)
```

Note the asymmetry: inside `control`, plain classical helpers need no flag; inside
`dagger`, they do.

```python
@guppy(daggerable=True)
def daggerable_classical_helper() -> int:
    return 0
```

## Higher-order modifiers

To take a *function* as an argument and modify it, annotate the parameter with
`Controllable`, `Daggerable`, or `Unitary` (all from `guppylang.std.builtins`):

```python
from guppylang.std.builtins import Controllable, Daggerable, Unitary

@guppy
def apply_controlled(op: Controllable[[qubit], None], c: qubit, q: qubit) -> None:
    with control(c):
        op(q)

@guppy
def apply_dagger(op: Daggerable[[qubit], None], q: qubit) -> None:
    with dagger:
        op(q)

@guppy
def apply_controlled_dagger(op: Unitary[[qubit], None], c: qubit, q: qubit) -> None:
    with control(c), dagger:
        op(q)
```

These are **protocols** (see `./protocols.md`), so passing a function without
the needed capability is rejected at the call site:

```python
@guppy(daggerable=True)
def only_daggerable(q: qubit) -> None:
    s(q)

@guppy
def broken(c: qubit, q: qubit) -> None:
    apply_controlled(only_daggerable, c, q)   # error
```

> `Error: Missing protocol implementation` … *Type `def only_daggerable(q: qubit) -> None`* …

Passing a `unitary=True` function works everywhere, since `unitary` implies both.

## Comptime functions with flags

`@guppy.comptime` functions can be generic and carry modifier flags. Python
control flow is evaluated at compile time, so it must not depend on a dynamic
Guppy argument; gate calls are emitted for runtime. A unitary function cannot
allocate or measure qubits.

```python
from guppylang import guppy
from guppylang.std.builtins import array, control, dagger, nat
from guppylang.std.quantum import cx, qubit

@guppy.comptime(unitary=True)
def ladder[n: nat](qs: array[qubit, n]) -> None:
    for q0, q1 in zip(qs[:-1], qs[1:]):
        cx(q0, q1)

@guppy
def controlled_inverse(c: qubit, qs: array[qubit, 3]) -> None:
    with control(c), dagger:
        ladder(qs)
```

## Loaded pytket circuits

`guppy.load_pytket` infers modifier capabilities from the circuit's contents. A
unitary-only circuit can be controlled and daggered; a circuit containing
measurements, resets, or discards cannot.

```python
from pytket import Circuit

circuit = Circuit(1)
circuit.H(0)
hadamard = guppy.load_pytket("hadamard", circuit, use_arrays=False)

@guppy
def controlled_inverse_circuit(c: qubit, q: qubit) -> None:
    with control(c), dagger:
        hadamard(q)          # OK — circuit is unitary
```

Add `circuit.measure_all()` and the same block fails with
`Error: Unitary constraint violation`.

See `./interop_pytket_qiskit.md` for the loading API itself.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| `with dagger():` | `dagger` takes no arguments — `with dagger:` |
| Allocating or measuring inside `control`/`dagger` | Move it outside the block |
| `if`/`for` inside `dagger` | Not allowed at all; restructure, or use `@guppy.comptime` |
| Calling an unflagged helper inside `dagger` | Add `daggerable=True` (or `unitary=True`) to the callee |
| Declaring `unitary=True` on a body that measures | Flags are verified — drop the flag or the measurement |
| `with power(n):` fails to compile | Call `enable_experimental_features()` first |
| Passing a `daggerable`-only function to a `Controllable[...]` param | Flag the function `unitary=True` |

## Custom implementations in Guppy 1.1

Use a **class decorated with `@guppy.unitary`** when the automatic transformation
is unsuitable. This is different from the function flag `@guppy(unitary=True)`.
The decorated name is called as a function: `phase(q)`, without constructing an
instance. Methods have no `self` and do not use `@staticmethod`.

```python
from guppylang import guppy
from guppylang.std.builtins import array, control, nat
from guppylang.std.quantum import qubit, s, sdg

@guppy.unitary
class phase:
    @guppy
    def __call__(q: qubit) -> None:
        s(q)

    @guppy
    def daggered(q: qubit) -> None:
        sdg(q)

    @guppy
    def controlled[n: nat](q: qubit, controls: array[qubit, n]) -> None:
        with control(controls):
            s(q)

    @guppy
    def ctrl_daggered[n: nat](q: qubit, controls: array[qubit, n]) -> None:
        with control(controls):
            sdg(q)
```

The compiler dispatches modified calls to these implementations. Controlled
methods append a borrowed control array **after the original arguments**, with
an additional generic `nat` parameter for its length. `daggered` matches the
original signature. Decorate each implementation with plain `@guppy`; flags for
automatic fallback belong on `__call__`, not on the custom methods.

Provide all four methods for a fully explicit implementation. To omit a variant,
ensure that `__call__` has the appropriate automatic modifier flags. In particular,
providing `daggered` and `controlled` does not automatically supply
`ctrl_daggered`: supply that method too, or make `__call__` automatically unitary.
The checker rejects inconsistent combinations.

Custom bodies can contain loops or other operations that automatic daggering
rejects. This does not relax the rules for an ordinary `with dagger:` body. The
compiler checks types and ownership, **not equivalence to the intended unitary**.
Preserve coherent controls, relative phases, and ancilla cleanup yourself.

Run [example 16](../examples/16_custom_modifiers.py) for implementations with loops
and simulation checks of the inverse, coherent control, and combined modifiers.
See [the tagged source map](guppy_1_1.md#authoritative-sources) for exact release APIs.

For the compute/phase/uncompute synthesis pattern, see
[custom modifier synthesis](custom_modifiers.md) and
[example 21](../examples/21_custom_modifiers.py).
