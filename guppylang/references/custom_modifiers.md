# Custom implementations of control and dagger

Use ordinary `@guppy(unitary=True)` plus automatic modifiers first. A custom
implementation is useful when you know a cheaper synthesis, such as controlling
only the middle operation of a compute/phase/uncompute circuit.

## Control only the phase step

Let `P` compute parity with a CX. The circuit `P; Rz(theta); P` can be controlled
by leaving the two CXs unconditional and controlling only `Rz`. When the controls
are false, the two CXs cancel. When true, the circuit applies the intended parity
phase, including its phase relative to the inactive branch.

```python
from guppylang import guppy
from guppylang.std.angles import angle
from guppylang.std.builtins import array, control, nat
from guppylang.std.quantum import cx, qubit, rz

@guppy.unitary
class parity_phase:
    @guppy
    def __call__(left: qubit, right: qubit, theta: angle) -> None:
        cx(left, right)
        rz(right, theta)
        cx(left, right)

    @guppy
    def daggered(left: qubit, right: qubit, theta: angle) -> None:
        cx(left, right)
        rz(right, -theta)
        cx(left, right)

    @guppy
    def controlled[n: nat](
        left: qubit, right: qubit, theta: angle, controls: array[qubit, n]
    ) -> None:
        cx(left, right)
        with control(controls):
            rz(right, theta)
        cx(left, right)

    @guppy
    def ctrl_daggered[n: nat](
        left: qubit, right: qubit, theta: angle, controls: array[qubit, n]
    ) -> None:
        cx(left, right)
        with control(controls):
            rz(right, -theta)
        cx(left, right)
```

`parity_phase` acts as a callable, rather than an object to instantiate. The
methods have no Python `self` here. `daggered` takes the original arguments;
`controlled` and `ctrl_daggered` append a generic borrowed control-qubit array.
All four implementations are explicit here, so combined control and dagger have
an unambiguous implementation. Do not recursively call the same custom modifier
from its own controlled implementation.

Use it from Guppy as:

```python
from guppylang.std.builtins import dagger

@guppy
def apply_inverse(c: qubit, left: qubit, right: qubit, theta: angle) -> None:
    with control(c), dagger:
        parity_phase(left, right, theta)
```

A normal struct or enum can also contain a nested `@guppy.unitary` class to define
a method in 1.2. Its implementations include the receiver as their first argument
and must agree on its type and borrowing. Use this when the operation is naturally
part of a data type's API; do not turn a standalone gate into a stateful object
merely to attach custom synthesis.

## Validate semantics, including coherent controls

The compiler checks signatures and supported operations, but cannot prove your
custom implementation equals the intended controlled or inverse circuit. Test:

- Both inactive and active controls, and controls in superposition. A global phase
  in the unmodified circuit becomes a relative phase under control.
- Forward followed by inverse, and the combined controlled-inverse operation.
- Generic control/register sizes used by callers and representative angle values.

[`examples/21_custom_modifiers.py`](../examples/21_custom_modifiers.py) compares the
custom control and controlled inverse with automatic synthesis of a reference
function, using superposition inputs and an inverse circuit to detect phase errors.
Use the statevector simulator: a controlled Clifford operation can be non-Clifford.

Source: [custom modifier guide](https://docs.quantinuum.com/guppy/language_guide/modifiers/custom.html)
and the `guppy.unitary` API shipped with guppylang 1.2.5 (`quantinuum-nexus~=26.2.0`;
class and method docstrings inside `@guppy.unitary` are supported and ignored by
the compiler since `1.2.1`).
