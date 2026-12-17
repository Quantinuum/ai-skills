# Pauli API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.pauli.pauli`

### `pauli_to_gate`

Import: `from guppyalgos.primitives.pauli.pauli import pauli_to_gate`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/pauli/pauli.py#L14).

```python
def pauli_to_gate[n_q: nat](pauli_string: zqp.String, size: int) -> GuppyFunctionDefinition[array[qubit, n_q], None]:
```

Produce a guppy function to apply a zixy String.

Args:
    pauli_string (zqp.String): zixy string for the Pauli to be applied
    size (int): size of the register to apply the Pauli on

Returns:
    GuppyFunctionDefinition that takes in a qarray[size] and applies the pauli.

Kind: Python host function/factory.

### `pauli_to_cntrl_gate`

Import: `from guppyalgos.primitives.pauli.pauli import pauli_to_cntrl_gate`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/pauli/pauli.py#L45).

```python
def pauli_to_cntrl_gate[n_q: nat](pauli_string: zqp.String, size: int, phase: float=0.0) -> GuppyFunctionDefinition[[qubit, array[qubit, n_q]], None]:
```

Produce a Guppy function for :math:`e^{i\pi\phi}P` under one control.

Args:
    pauli_string: Zixy string for the controlled Pauli to be applied.
    size: Size of the register to apply the Pauli on.
    phase: Phase applied to the active control branch, in half-turns.

Returns:
    GuppyFunctionDefinition that takes in a control qubit and  array[size] and
    applies the pauli controlled on the control qubit.

Kind: Python host function/factory.

### `pauli_to_z_basis`

Import: `from guppyalgos.primitives.pauli.pauli import pauli_to_z_basis`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/pauli/pauli.py#L83).

```python
def pauli_to_z_basis[n_q: nat](pauli_string: zqp.String, size: int, dagger: bool=False) -> GuppyFunctionDefinition[array[qubit, n_q], None]:
```

Produce a guppy function to change basis to/from Z-basis for a zixy String.

Args:
    pauli_string (zqp.String): zixy string for the Pauli to change basis for
    size (int): size of the register to apply the basis change on
    dagger (bool): whether to return the dagger operation (i.e. from Z-basis to
        Pauli basis). Default False (i.e. from Pauli basis to Z-basis).

Returns:
    GuppyFunctionDefinition that takes in a qarray[size] and applies the basis
    change.

Kind: Python host function/factory.


## `guppyalgos.primitives.pauli.pauli_exp.pauli_exp`

### `pauli_exp`

Import: `from guppyalgos.primitives.pauli.pauli_exp.pauli_exp import pauli_exp`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/pauli/pauli_exp/pauli_exp.py#L19).

```python
def pauli_exp[n_state_q: nat](pauli_string: zqp.String, n_qubits: int, cx_ladder: type[Ladder]=CXLadderLog, rz_method: GuppyFunctionDefinition[[qubit, angle], None]=rz) -> GuppyFunctionDefinition[[array[qubit, n_state_q], angle], None]:
```

Generate a guppy function to apply the exponential of a Pauli string.

Kind: Python host function/factory.

### `cntrl_pauli_exp`

Import: `from guppyalgos.primitives.pauli.pauli_exp.pauli_exp import cntrl_pauli_exp`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/pauli/pauli_exp/pauli_exp.py#L101).

```python
def cntrl_pauli_exp[n_state_q: nat](pauli_string: zqp.String, n_qubits: int, cx_ladder: type[Ladder]=CXLadderLog, controlled_rz_method: GuppyFunctionDefinition[[qubit, qubit, angle], None]=crz, rz_method: GuppyFunctionDefinition[[qubit, angle], None]=rz) -> GuppyFunctionDefinition[[qubit, array[qubit, n_state_q], angle], None]:
```

Generate a controlled Pauli exponential using the conjugation pattern.

Args:
    pauli_string (zqp.String): zixy String representing the Pauli to be
        exponentiated
    n_qubits: number of qubits in the register to apply the Pauli exponential on
    cx_ladder (Ladder): CX ladder, implements Ladder protocol.
    controlled_rz_method (GuppyFunctionDefinition): Controlled RZ decomposition
        method to use for the terminal controlled rotation
    rz_method (GuppyFunctionDefinition): Single-qubit phase implementation used
        for the all-identity controlled exponential

Kind: Python host function/factory.


## `guppyalgos.primitives.pauli.pauli_exp.pauli_exp_depth1`

### `pauli_exp_depth1`

Import: `from guppyalgos.primitives.pauli.pauli_exp.pauli_exp_depth1 import pauli_exp_depth1`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/pauli/pauli_exp/pauli_exp_depth1.py#L124).

```python
def pauli_exp_depth1[n_state_q: nat](pauli_string: zqp.String, n_qubits: int, rz_method: GuppyFunctionDefinition[[qubit, angle], None]=rz) -> GuppyFunctionDefinition[[array[qubit, n_state_q], angle], None]:
```

Generate a depth-1 Pauli phasor gadget for a Pauli string.

Args:
    pauli_string (zqp.String): zixy string to exponentiate.
    n_qubits: total register size.
    rz_method (GuppyFunctionDefinition): single-qubit phase method used for
        the terminal phase rotation.

Returns:
    Guppy function implementing ``exp(-i * theta/2 * P)`` on the input register.

Kind: Python host function/factory.
