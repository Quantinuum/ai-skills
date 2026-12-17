# Gate Decompositions API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.gate_decompositions.and_op.and_compute`

### `temp_and_t_state_compute`

Import: `from guppyalgos.primitives.gate_decompositions.and_op.and_compute import temp_and_t_state_compute`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/and_op/and_compute.py#L14).

```python
def temp_and_t_state_compute(q0: qubit, q1: qubit, t_qubit: qubit) -> None:
```

Temporary AND computation acting on T state target.

Args:
    q0 (qubit): The first input qubit.
    q1 (qubit): The second input qubit.
    t_qubit (qubit): The target qubit to store the result.
        Must be in the $|T>$ state.

Kind: `@guppy`.

### `temp_and_compute`

Import: `from guppyalgos.primitives.gate_decompositions.and_op.and_compute import temp_and_compute`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/and_op/and_compute.py#L40).

```python
def temp_and_compute(q0: qubit, q1: qubit, t_qubit: qubit) -> None:
```

Temporary AND computation acting on 0 state target.

Args:
    q0 (qubit): The first input qubit.
    q1 (qubit): The second input qubit.
    t_qubit (qubit): The target qubit to store the result. Begins in $\ket{0}$

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.and_op.and_temporary`

### `temp_and_comp_index`

Import: `from guppyalgos.primitives.gate_decompositions.and_op.and_temporary import temp_and_comp_index`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/and_op/and_temporary.py#L19).

```python
def temp_and_comp_index(control_q0: qubit, control_0_ind: bool, control_q1: qubit, control_1_ind: bool, and_operation: Callable[[qubit, qubit, qubit], None]) -> qubit:
```

Compute a temporary AND operation and return the target qubit.

Args:
    control_q0 (qubit): The first control qubit.
    control_0_ind (bool): Indicator for the first control qubit.
    control_q1 (qubit): The second control qubit.
    control_1_ind (bool): Indicator for the second control qubit.
    and_operation (Callable[[qubit, qubit, qubit], None]): The AND operation
         to apply.

Returns:
    qubit: The target qubit storing the result.

Kind: `@guppy`.

### `temp_and_uncomp_index`

Import: `from guppyalgos.primitives.gate_decompositions.and_op.and_temporary import temp_and_uncomp_index`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/and_op/and_temporary.py#L56).

```python
def temp_and_uncomp_index(target_q: qubit @ owned, control_q0: qubit, control_0_ind: bool, control_q1: qubit, control_1_ind: bool, and_operation: Callable[[qubit, qubit, qubit], None]) -> None:
```

Uncompute a temporary AND operation and discard the target qubit.

Args:
    target_q (qubit @ owned): The target qubit storing the result.
    control_q0 (qubit): The first control qubit.
    control_0_ind (bool): Indicator for the first control qubit.
    control_q1 (qubit): The second control qubit.
    control_1_ind (bool): Indicator for the second control qubit.
    and_operation (Callable[[qubit, qubit, qubit], None]): The AND operation
         to apply.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.and_op.and_uncompute`

### `temp_and_uncompute`

Import: `from guppyalgos.primitives.gate_decompositions.and_op.and_uncompute import temp_and_uncompute`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/and_op/and_uncompute.py#L17).

```python
def temp_and_uncompute(q_0: qubit, q_1: qubit, target_q: qubit) -> None:
```

Uncompute the logical AND operation.

Args:
    q_0 (qubit): The first input qubit.
    q_1 (qubit): The second input qubit.
    target_q (qubit): The auxiliary qubit used in computation.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.and_op.utils`

### `index_and`

Import: `from guppyalgos.primitives.gate_decompositions.and_op.utils import index_and`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/and_op/utils.py#L17).

```python
def index_and(target_q: qubit, control_q0: qubit, control_0_ind: bool, control_q1: qubit, control_1_ind: bool, and_operation: Callable[[qubit, qubit, qubit], None]) -> None:
```

Perform an AND operation on indexed control qubits and store the result.

Args:
    target_q (qubit): The target qubit to store the result.
    control_q0 (qubit): The first control qubit.
    control_0_ind (bool): Indicator for the first control qubit.
    control_q1 (qubit): The second control qubit.
    control_1_ind (bool): Indicator for the second control qubit.
    and_operation (Callable[[qubit, qubit, qubit], None]): The AND operation
        to apply.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.cnx.ccu`

### `ccx`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu import ccx`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu.py#L13).

```python
def ccx(control1: qubit, control2: qubit, target: qubit) -> None:
```

CCX gate implementation.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccy`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu import ccy`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu.py#L40).

```python
def ccy(control1: qubit, control2: qubit, target: qubit) -> None:
```

CCY gate implementation.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccz`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu import ccz`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu.py#L68).

```python
def ccz(control1: qubit, control2: qubit, target: qubit) -> None:
```

CCZ gate implementation.

Kind: `@guppy`.

### `ccry_toffoli`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu import ccry_toffoli`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu.py#L96).

```python
def ccry_toffoli(control1: qubit, control2: qubit, target: qubit, theta: angle) -> None:
```

CCRy gate implementation using toffolis.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.
    theta: The rotation angle.

Kind: `@guppy`.

### `ccry_cx`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu import ccry_cx`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu.py#L128).

```python
def ccry_cx(control1: qubit, control2: qubit, target: qubit, theta: angle) -> None:
```

CCRy gate implementation using cx gates.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.
    theta: The rotation angle.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase`

### `ccz_rel_phase`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase import ccz_rel_phase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu_rel_phase.py#L12).

```python
def ccz_rel_phase(control1: qubit, control2: qubit, target: qubit) -> None:
```

CCZ gate implementation up to a relative phase.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccz_rel_phase_dg`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase import ccz_rel_phase_dg`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu_rel_phase.py#L46).

```python
def ccz_rel_phase_dg(control1: qubit, control2: qubit, target: qubit) -> None:
```

Adjoint of the CCZ implementation up to a relative phase.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccu_phase_correction`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase import ccu_phase_correction`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu_rel_phase.py#L67).

```python
def ccu_phase_correction(control1: qubit, control2: qubit) -> None:
```

Phase correction circuit for relative phase implementations of CCU gates.

Args:
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccu_phase_correction_dg`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase import ccu_phase_correction_dg`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu_rel_phase.py#L93).

```python
def ccu_phase_correction_dg(control1: qubit, control2: qubit) -> None:
```

Phase correction for relative phase of CCU gates using the adjoint circuit.

Args:
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccx_rel_phase`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase import ccx_rel_phase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu_rel_phase.py#L110).

```python
def ccx_rel_phase(control1: qubit, control2: qubit, target: qubit) -> None:
```

CCX gate implementation up to a relative phase.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.

### `ccx_rel_phase_dg`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.ccu_rel_phase import ccx_rel_phase_dg`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/ccu_rel_phase.py#L135).

```python
def ccx_rel_phase_dg(control1: qubit, control2: qubit, target: qubit) -> None:
```

CCX gate implementation up to a relative phase using the adjoint circuit.

Args:
    target: The target qubit.
    control1: The first control qubit.
    control2: The second control qubit.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.cnx.cnu`

### `MultiCntrlFunction`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnu import MultiCntrlFunction`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnu.py#L12).

```python
class MultiCntrlFunction[m: nat, TargetRegs]:
```

Apply a singly controlled operation using an AND of `m` controls (`m >= 1`) and a selectable self-inverse `cnx_kernel`. When `m == 1`, passes `controls[0]` directly without allocating workspace; when `m > 1`, allocates one clean work qubit in addition to kernel ancillas.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
operation: Function[[qubit, TargetRegs], None]
cnx_kernel: Function[[array[qubit, m], qubit], None]
```

```python
def compose(self, controls: array[qubit, m], targets: TargetRegs) -> None:
```
Compute the control predicate, apply `self.operation`, and uncompute.


## `guppyalgos.primitives.gate_decompositions.cnx.cnx`

### `cnx`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx import cnx`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx.py#L18).

```python
def cnx[n_controls: nat](control: array[qubit, n_controls], target: qubit) -> None:
```

Apply efficient cnx in terms of number of 2q gates.

Args:
    control (array[qubit, n_controls]): register of control qubits.
    target (qubit): target qubit.

Kind: `@guppy`.

### `cnx_single_ancilla`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx import cnx_single_ancilla`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx.py#L55).

```python
def cnx_single_ancilla[n_controls: nat](control: array[qubit, n_controls], target: qubit) -> None:
```

Cnx requiring only a single ancilla.

Args:
    control (array[qubit, n_controls]): register of control qubits.
    target (qubit): target qubit.

Kind: `@guppy`.

### `cnx_toffoli_ladder`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx import cnx_toffoli_ladder`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx.py#L89).

```python
def cnx_toffoli_ladder[n_controls: nat](control: array[qubit, n_controls], target: qubit) -> None:
```

Cnx using n_controls - 2 zeroed ancillas.

Args:
    control (array[qubit, n_controls]): register of control qubits.
    target (qubit): target qubit.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.cnx.cnx_approx`

### `cnx_approx`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx_approx import cnx_approx`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx_approx.py#L17).

```python
def cnx_approx[n_ctrl: nat](n_ctrl: int, epsilon: float, cnx_method: GuppyFunctionDefinition[[array[qubit, n_ctrl], qubit], None]=cnx) -> GuppyFunctionDefinition[[array[qubit, n_ctrl], qubit, RNG], None]:
```

Generate a Guppy function to apply an approximate multi-controlled X gate.

Args:
    n_ctrl: Number of control qubits.
    epsilon: Error value for the approximation (diamond distance).
    cnx_method (GuppyFunctionDefinition): Gate implementation to use for the
        exact $C^kX$ gate.

Returns:
    GuppyFunctionDefinition[[array[qubit, n_ctrl], qubit, RNG], None]:
        Function taking an array of control qubits, a target qubit, and a
        random number generator; applies approximate $C^nX$ gate.

Kind: Python host function/factory.


## `guppyalgos.primitives.gate_decompositions.cnx.cnx_cca`

### `cat_cca`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx_cca import cat_cca`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx_cca.py#L49).

```python
def cat_cca(q0: qubit, q1: qubit, target: qubit) -> None:
```

Catalyze a conditionally clean ancilla.

Kind: `@guppy`.

### `cnx_cca_logdepth`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx_cca import cnx_cca_logdepth`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx_cca.py#L603).

```python
def cnx_cca_logdepth[n_controls: nat](controls: array[qubit, n_controls], target: qubit) -> None:
```

Apply a logarithmic-depth CCA-based cnx.

Args:
    controls (array[qubit, n_controls]): register of control qubits.
    target (qubit): target qubit.

Kind: `@guppy`.

### `cnx_cca_logdepth_dirty`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx_cca import cnx_cca_logdepth_dirty`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx_cca.py#L657).

```python
def cnx_cca_logdepth_dirty[n_controls: nat](controls: array[qubit, n_controls], target: qubit, borrowed_a: qubit, borrowed_b: qubit) -> None:
```

Apply a logarithmic-depth CCA-based cnx using 2 dirty ancillae.

Args:
    controls (array[qubit, n_controls]): register of control qubits.
    target (qubit): target qubit.
    borrowed_a (qubit): first borrowed ancilla.
    borrowed_b (qubit): second borrowed ancilla.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.cnx.cnx_teleportation`

### `cnx_teleportation`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnx_teleportation import cnx_teleportation`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnx_teleportation.py#L25).

```python
def cnx_teleportation[n_controls: nat](control: array[qubit, n_controls], target: qubit) -> None:
```

Apply cnx using the teleportation protocol.

Args:
    control (array[qubit, n_controls]): register of control qubits.
    target (qubit): target qubit.

Kind: `@guppy`.


## `guppyalgos.primitives.gate_decompositions.cnx.cnz`

### `cnz`

Import: `from guppyalgos.primitives.gate_decompositions.cnx.cnz import cnz`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/gate_decompositions/cnx/cnz.py#L12).

```python
def cnz[n_controls: nat](controls: array[qubit, n_controls], target: qubit, cnx_box: Function[[array[qubit, n_controls], qubit], None]) -> None:
```

Apply cnz by conjugating the provided cnx_box.

Args:
    controls: The array of control qubits.
    target: The target qubit.
    cnx_box: The cnx box to use for the decomposition.

Kind: `@guppy`.
