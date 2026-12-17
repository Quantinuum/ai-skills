# State Preparation API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.state_preparation.basis_rotation`

### `basis_rotation_implementation`

Import: `from guppyalgos.primitives.state_preparation.basis_rotation import basis_rotation_implementation`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/basis_rotation.py#L16).

```python
def basis_rotation_implementation(mode_matrix: NDArray[numpy.float64], elementary_rotation: GuppyFunctionDefinition[[qubit, qubit, angle], None] | None=None, elementary_phase_rz_method: GuppyFunctionDefinition[[qubit, angle], None]=rz, atol: float=1e-10) -> tuple[GuppyFunctionDefinition, list[tuple[int, int, float]], list[tuple[int, float]], float]:
```

Build a Guppy callable for a real mode-basis rotation.

Kind: Python host function/factory.


## `guppyalgos.primitives.state_preparation.dicke_state`

### `dicke_nk`

Import: `from guppyalgos.primitives.state_preparation.dicke_state import dicke_nk`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/dicke_state.py#L17).

```python
def dicke_nk[n: nat](qs: array[qubit, n], k: int @ comptime) -> None:
```

Prepare a Dicke state on a given register for k excitations.

Args:
    qs (array of qubits): Register of qubits where to prepare the state.
    k (int): Number of excitations.

Kind: `@guppy`.

### `u_nk`

Import: `from guppyalgos.primitives.state_preparation.dicke_state import u_nk`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/dicke_state.py#L40).

```python
def u_nk[n: nat](qs: array[qubit, n], k: int @ comptime) -> None:
```

Apply the unitary U_nk.

Kind: `@guppy.comptime`.

### `scs_m_t`

Import: `from guppyalgos.primitives.state_preparation.dicke_state import scs_m_t`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/dicke_state.py#L50).

```python
def scs_m_t[n: nat](qs: array[qubit, n], m: int @ comptime, t: int @ comptime) -> None:
```

Apply a Split and Cyclic Shift.

Kind: `@guppy.comptime`.


## `guppyalgos.primitives.state_preparation.ghz`

### `ghz_state`

Import: `from guppyalgos.primitives.state_preparation.ghz import ghz_state`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/ghz.py#L18).

```python
def ghz_state[n: nat](q: array[qubit, n]) -> None:
```

Build a GHZ state from $\ket{0}$ using a log depth CX ladder.

Args:
    q (array[qubit, n]): Array of qubits to prepare the GHZ state on (`n > 1`).

Kind: `@guppy.comptime(unitary=True)` (usable inside `with dagger:` and `with control(...):` in `guppyalgos 0.2.0`).


## `guppyalgos.primitives.state_preparation.phase_gradient`

### `Convention`

Import: `from guppyalgos.primitives.state_preparation.phase_gradient import Convention`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/phase_gradient.py#L15).

```python
class Convention(IntEnum):
```

Register convention for phase-gradient state preparation.

Kind: Python class.

Fields / enum members (struct constructor arguments follow field order):
```python
Standard = 0
Reciprocal = 1
```

### `phase_gradient`

Import: `from guppyalgos.primitives.state_preparation.phase_gradient import phase_gradient`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/phase_gradient.py#L29).

```python
def phase_gradient[n_pg: nat](n_qubits: int, convention: Convention=Convention.Standard, rz_method: GuppyFunctionDefinition[[qubit, angle], None]=rz) -> GuppyFunctionDefinition[[array[qubit, n_pg]], None]:
```

Prepare a phase gradient (Fourier) state on n_qubits qubits.

Args:
    n_qubits: Number of qubits in the register.
    convention: Register convention used to assign the phase schedule.
        Defaults to :class:`Convention.Standard`.
    rz_method: Rz decomposition method to use for each qubit rotation.
        The callable must have signature ``(qubit, angle) -> None``.
        Defaults to the standard guppy :func:`~guppylang.std.quantum.rz`.

Returns:
    GuppyFunctionDefinition: A Guppy function that, given an array of
    ``n_qubits`` qubits initialized in the :math:`|0\rangle` state,
    prepares the phase gradient state in-place.

Kind: Python host function/factory.


## `guppyalgos.primitives.state_preparation.uniform`

### `uniform_state`

Import: `from guppyalgos.primitives.state_preparation.uniform import uniform_state`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/state_preparation/uniform.py#L19).

```python
def uniform_state[n: nat](num_nonzero_amplitudes: int, cnx_box: GuppyFunctionDefinition[[array[qubit, n], qubit], None]=cnx, comparator_box: GuppyFunctionDefinition[[array[qubit, n], array[qubit, n], qubit], None]=comparator_ripple_cuccaro, dagger: bool=False) -> GuppyFunctionDefinition[[array[qubit, n]], None]:
```

Prepare a uniform state over the first `num_nonzero_amplitudes` basis states.

Args:
    num_nonzero_amplitudes (int):
            The number of non-zero amplitudes of the uniform state.
    cnx_box (GuppyFunctionDefinition, optional):
            The multi-controlled CNOT function. Defaults to `cnx`.
    comparator_box (GuppyFunctionDefinition, optional):
            The comparator function. Defaults to `ripple_carry_subtractor`.
    dagger (bool):
        Return the dagger of the state prep if True, only relevant for the case
        where `num_nonzero_amplitudes` is not a power of 2.

Returns:
    GuppyFunctionDefinition: A Guppy function that prepares the uniform state
    on `ceil(log2(L))` qubits.

Notes:
    - If `num_nonzero_amplitudes` is equal to $2^n$, the function applies a
      Hadamard transformation to prepare the uniform state.
    - If `num_nonzero_amplitudes` is not a power of 2,
        additional ancilla qubits will be required for applying amplitude
        amplification. (minimum 1, but currently n+1)

Kind: Python host function/factory.
