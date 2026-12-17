# Subroutines API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.subroutines.equality.equality_test`

### `equality_test`

Import: `from guppyalgos.primitives.subroutines.equality.equality_test import equality_test`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/equality/equality_test.py#L13).

```python
def equality_test[n_register_qubits: nat](cnx_box: Callable[[array[qubit, n_register_qubits], qubit], None], lhs: array[qubit, n_register_qubits], rhs: array[qubit, n_register_qubits], flag: qubit) -> None:
```

Flip ``flag`` when two same-sized registers encode the same basis state.

Args:
    cnx_box: Exact multi-controlled X implementation acting on the temporary
        comparison register and the flag qubit.
    lhs: First input register.
    rhs: Second input register, used as temporary workspace during the
        comparison and restored before returning.
    flag: Target qubit flipped iff the original input registers were equal.

Kind: `@guppy`.


## `guppyalgos.primitives.subroutines.fanout.fanout_basic`

### `fanout_basic`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_basic import fanout_basic`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_basic.py#L12).

```python
def fanout_basic[n_data_qubits: nat](control: qubit, data_qs: array[qubit, n_data_qubits]) -> None:
```

Apply basic fanout to one flat data register.

Kind: `@guppy`.


## `guppyalgos.primitives.subroutines.fanout.fanout_helpers`

### `fanout_from_data`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_helpers import fanout_from_data`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_helpers.py#L14).

```python
def fanout_from_data(data: list[bool] | list[list[bool]], fan_out_flat_fn: GuppyFunctionDefinition) -> GuppyFunctionDefinition:
```

Build a single- or multi-register fanout from a flat Guppy operation.

Args:
    data: Boolean mask for one target register or equally sized masks for
        a rectangular register array.
    fan_out_flat_fn: In-place Guppy operation that borrows the control and
        flat data-qubit register.

Returns:
    A Guppy function accepting a control and target register shape
    matching ``data``.

Raises:
    TypeError: If ``data`` is not a non-empty boolean list or nested list.
    ValueError: If nested target masks have unequal lengths.

Kind: Python host function/factory.


## `guppyalgos.primitives.subroutines.fanout.fanout_log`

### `fanout_log`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_log import fanout_log`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_log.py#L12).

```python
def fanout_log[n_data_qubits: nat](control: qubit, data_qs: array[qubit, n_data_qubits]) -> None:
```

Apply log depth fanout to one flat data register.

Kind: `@guppy`.


## `guppyalgos.primitives.subroutines.fanout.fanout_measurement`

### `fanout_measurement_compute_total_qubits`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_measurement import fanout_measurement_compute_total_qubits`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_measurement.py#L23).

```python
def fanout_measurement_compute_total_qubits(n_state_qubits: int) -> int:
```

Return the peak qubit count required by fanout compute.

Args:
    n_state_qubits: Number of zero-initialized copy qubits to produce.

Returns:
    Total number of target, copy, and equal-check qubits.

Kind: Python host function/factory.

### `fanout_measurement_compute`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_measurement import fanout_measurement_compute`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_measurement.py#L42).

```python
def fanout_measurement_compute[n_state_qubits: nat](q_target: qubit, qs_target_copies: array[qubit, n_state_qubits]) -> None:
```

Fan out a target qubit into a supplied zero-state register.

Args:
    q_target: Qubit whose computational-basis value is copied.
    qs_target_copies: Caller-provided target register initialized to zero.

Kind: `@guppy`.

### `fanout_measurement_uncompute`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_measurement import fanout_measurement_uncompute`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_measurement.py#L105).

```python
def fanout_measurement_uncompute[n_state_qubits: nat](q_target: qubit, qs_copies: array[qubit, n_state_qubits]) -> None:
```

Uncompute a fanout copy register back to zero in place.

Args:
    q_target: Original target qubit used to create the copies.
    qs_copies: Caller-owned copy register to restore to zero.

Kind: `@guppy`.

### `fanout_measurement_parity_total_qubits`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_measurement import fanout_measurement_parity_total_qubits`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_measurement.py#L140).

```python
def fanout_measurement_parity_total_qubits(n_state_qubits: int) -> int:
```

Return the qubit count required by parity-based measurement fanout.

Args:
    n_state_qubits: Number of fanout target qubits.

Returns:
    Total number of control, target, and ancilla qubits.

Kind: Python host function/factory.

### `fanout_measurement_parity`

Import: `from guppyalgos.primitives.subroutines.fanout.fanout_measurement import fanout_measurement_parity`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/fanout/fanout_measurement.py#L159).

```python
def fanout_measurement_parity[n_state_qubits: nat](q_target: qubit, qs_inputs: array[qubit, n_state_qubits]) -> None:
```

Apply parity-based measurement-assisted fanout to a target register.

Args:
    q_target: Control qubit whose value is fanned out.
    qs_inputs: Target register. Its length determines the circuit and
        ancilla sizes at compile time.

Kind: `@guppy`.


## `guppyalgos.primitives.subroutines.ladders.ccx_v_chain`

### `ccx_v_chain`

Import: `from guppyalgos.primitives.subroutines.ladders.ccx_v_chain import ccx_v_chain`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/ccx_v_chain.py#L30).

```python
def ccx_v_chain[n: nat](controls_a: array[qubit, n], controls_b: array[qubit, n], target: qubit) -> None:
```

Apply the CCX V chain in linear depth with 2n - 1 Toffoli gates.

Args:
    controls_a (array[qubit, n]): Chain register, restored at the end.
    controls_b (array[qubit, n]): Second control of each Toffoli.
    target (qubit): Qubit flipped by the middle Toffoli.

Kind: `@guppy`.

### `ccx_v_chain_logdepth`

Import: `from guppyalgos.primitives.subroutines.ladders.ccx_v_chain import ccx_v_chain_logdepth`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/ccx_v_chain.py#L244).

```python
def ccx_v_chain_logdepth(n: int) -> GuppyFunctionDefinition:
```

Build the CCX V chain in O(n) gates and O(log n) depth, ancilla free.

Args:
    n: Number of (controls_a, controls_b) pairs.

Returns:
    A Guppy function implementing the CCX V chain.

Kind: Python host function/factory.


## `guppyalgos.primitives.subroutines.ladders.cnx_ladder`

### `cnx_ladder_logdepth_num_ancilla`

Import: `from guppyalgos.primitives.subroutines.ladders.cnx_ladder import cnx_ladder_logdepth_num_ancilla`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/cnx_ladder.py#L17).

```python
def cnx_ladder_logdepth_num_ancilla(k: int) -> int:
```

Count the clean ancillae the log depth cnx ladder needs.

Args:
    k: Length of the ladder.

Kind: Python host function/factory.

### `cnx_ladder_logdepth`

Import: `from guppyalgos.primitives.subroutines.ladders.cnx_ladder import cnx_ladder_logdepth`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/cnx_ladder.py#L32).

```python
def cnx_ladder_logdepth(k: int, n: int, inverse: bool=False) -> GuppyFunctionDefinition:
```

Build a ladder of k C^nX gates in logarithmic depth.

Args:
    k: Length of the ladder.
    n: Number of controls of each gate.
    inverse: Apply the reverse gate sequence.

Returns:
    A Guppy function implementing the C^nX ladder in logarithmic depth.

Kind: Python host function/factory.


## `guppyalgos.primitives.subroutines.ladders.cx_ladder`

### `CXLadderLinear`

Import: `from guppyalgos.primitives.subroutines.ladders.cx_ladder import CXLadderLinear`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/cx_ladder.py#L14).

```python
class CXLadderLinear:
```

Linear depth CX Ladder.

Kind: `@guppy.struct`.

```python
def ascending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ascending linear CX ladder.

```python
def ascending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ascending linear CX ladder dagger.

```python
def descending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply descending linear CX ladder.

```python
def descending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply descending linear CX ladder dagger.

### `CXLadderLog`

Import: `from guppyalgos.primitives.subroutines.ladders.cx_ladder import CXLadderLog`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/cx_ladder.py#L66).

```python
class CXLadderLog:
```

Log depth CX Ladder from https://arxiv.org/abs/2501.16802.

Kind: `@guppy.struct`.

```python
def ascending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ascending log-depth CX ladder.

```python
def ascending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ascending log-depth CX ladder dagger.

```python
def descending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply descending log-depth CX ladder.

```python
def descending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply descending log-depth CX ladder dagger.

### `ladder_inds_from_ascending`

Import: `from guppyalgos.primitives.subroutines.ladders.cx_ladder import ladder_inds_from_ascending`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/cx_ladder.py#L130).

```python
def ladder_inds_from_ascending(asc_inds: list[tuple[int, int]], index_type: LadderIndexing) -> list[tuple[int, int]]:
```

Derive the gate indices of a ladder variant from its ascending indices.

Kind: Python host function/factory.

### `log_cx_ladder_indices`

Import: `from guppyalgos.primitives.subroutines.ladders.cx_ladder import log_cx_ladder_indices`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/cx_ladder.py#L156).

```python
def log_cx_ladder_indices(n_qubits: int) -> list[tuple[int, int]]:
```

Generate indices of control and target qubits for ascending log-depth CX ladder.

Args:
    n_qubits (int): The number of qubits.

Returns:
    list[tuple[int, int]]: List of tuples representing pairs of indices.

Kind: Python host function/factory.


## `guppyalgos.primitives.subroutines.ladders.ladder`

### `Ladder`

Import: `from guppyalgos.primitives.subroutines.ladders.ladder import Ladder`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/ladder.py#L10).

```python
class Ladder:
```

Protocol for ladders of gates.

Kind: `@guppy.protocol`.

```python
def ascending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ladder ascending in qubit index.

```python
def descending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ladder descending in qubit index.

```python
def ascending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply dagger of ascending ladder.

```python
def descending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply dagger of descending ladder.

### `LadderIndexing`

Import: `from guppyalgos.primitives.subroutines.ladders.ladder import LadderIndexing`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/ladder.py#L45).

```python
class LadderIndexing(Enum):
```

Variant of indexing for the 4 ladder impls.

Kind: Python class.

Fields / enum members (struct constructor arguments follow field order):
```python
ASCENDING = 0
DESCENDING = 1
ASCENDING_DAGGER = 2
DESCENDING_DAGGER = 3
```


## `guppyalgos.primitives.subroutines.ladders.toffoli_ladder`

### `ToffoliLadderLinear`

Import: `from guppyalgos.primitives.subroutines.ladders.toffoli_ladder import ToffoliLadderLinear`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/toffoli_ladder.py#L22).

```python
class ToffoliLadderLinear:
```

Linear-depth Toffoli ladder.

Kind: `@guppy.struct`.

```python
def ascending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ascending linear Toffoli ladder.

```python
def ascending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply ascending linear Toffoli ladder dagger.

```python
def descending[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply descending linear Toffoli ladder.

```python
def descending_dagger[n: nat](self, qs: array[qubit, n]) -> None:
```
Apply descending linear Toffoli ladder dagger.

```python
def n_gates(self, n_qubits: int) -> int:
```
Return the number of Toffoli gates in the ladder.

```python
def num_ancilla(self, n: int) -> int:
```
Return the number of ancillas required for this ladder.

### `ToffoliLadderLog`

Import: `from guppyalgos.primitives.subroutines.ladders.toffoli_ladder import ToffoliLadderLog`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/toffoli_ladder.py#L84).

```python
class ToffoliLadderLog:
```

Log depth Toffoli ladder from https://arxiv.org/abs/2510.00840 (Algorithm 1).

Kind: `@guppy.struct`.

```python
def ascending[n_q: nat](self, qs: array[qubit, n_q]) -> None:
```
Apply ascending log depth Toffoli ladder.

```python
def ascending_dagger[n_q: nat](self, qs: array[qubit, n_q]) -> None:
```
Apply ascending log depth Toffoli ladder dagger.

```python
def descending[n_q: nat](self, qs: array[qubit, n_q]) -> None:
```
Apply descending log depth Toffoli ladder.

```python
def descending_dagger[n_q: nat](self, qs: array[qubit, n_q]) -> None:
```
Apply descending log depth Toffoli ladder dagger.

```python
def ascending_with_cca[n_q: nat, n_a: nat](self, qs: array[qubit, n_q], anc: array[qubit, n_a]) -> None:
```
Apply ascending log depth Toffoli ladder on the given ancillae.

```python
def ascending_dagger_with_cca[n_q: nat, n_a: nat](self, qs: array[qubit, n_q], anc: array[qubit, n_a]) -> None:
```
Apply ascending log depth Toffoli ladder dagger on the given ancillae.

```python
def descending_with_cca[n_q: nat, n_a: nat](self, qs: array[qubit, n_q], anc: array[qubit, n_a]) -> None:
```
Apply descending log depth Toffoli ladder on the given ancillae.

```python
def descending_dagger_with_cca[n_q: nat, n_a: nat](self, qs: array[qubit, n_q], anc: array[qubit, n_a]) -> None:
```
Apply descending log depth Toffoli ladder dagger on the given ancillae.

```python
def n_gates(self, n_qubits: int) -> int:
```
Return the number of Toffoli gates in the ladder.

```python
def num_ancilla(self, n_q: int) -> int:
```
Return the number of ancilla qubits.

### `log_toffoli_ladder_num_ancilla`

Import: `from guppyalgos.primitives.subroutines.ladders.toffoli_ladder import log_toffoli_ladder_num_ancilla`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/ladders/toffoli_ladder.py#L324).

```python
def log_toffoli_ladder_num_ancilla(n_qubits: int) -> int:
```

Count the clean ancillae the log depth Toffoli ladder needs.

Args:
    n_qubits: Number of data qubits the ladder acts on.

Kind: Python host function/factory.


## `guppyalgos.primitives.subroutines.parity.parity`

### `parity_laqcc_total_qubits`

Import: `from guppyalgos.primitives.subroutines.parity.parity import parity_laqcc_total_qubits`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/parity/parity.py#L12).

```python
def parity_laqcc_total_qubits(n_input_qubits: int) -> int:
```

Return the total qubit count required by LAQCC parity.

Args:
    n_input_qubits: Number of input qubits whose parity is computed.

Returns:
    Total number of input, target, and ancilla qubits.

Kind: Python host function/factory.

### `parity_sequential`

Import: `from guppyalgos.primitives.subroutines.parity.parity import parity_sequential`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/parity/parity.py#L31).

```python
def parity_sequential[n_qs_qubits: nat](q_target: qubit, qs_inputs: array[qubit, n_qs_qubits]) -> None:
```

XOR the parity of the input register into a target qubit.

Args:
    q_target: Qubit into which the input parity is XORed.
    qs_inputs: Input register. Its length determines the circuit size at
        compile time.

Kind: `@guppy`.

### `parity_laqcc`

Import: `from guppyalgos.primitives.subroutines.parity.parity import parity_laqcc`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/parity/parity.py#L59).

```python
def parity_laqcc[n_qs_qubits: nat](q_target: qubit, qs_inputs: array[qubit, n_qs_qubits]) -> None:
```

XOR input parity into a target using measurement-assisted computation.

Args:
    q_target: Qubit into which the input parity is XORed.
    qs_inputs: Input register. Its length determines the circuit and
        ancilla sizes at compile time.

Kind: `@guppy`.


## `guppyalgos.primitives.subroutines.qft.qft`

### `qft`

Import: `from guppyalgos.primitives.subroutines.qft.qft import qft`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/qft/qft.py#L15).

```python
def qft[n_qft: nat](qs: array[qubit, n_qft]) -> None:
```

In-place quantum Fourier transform on qs.

Args:
    qs: Qubit register to perform the QFT on.

Returns:
    None

Kind: `@guppy`.

### `iqft`

Import: `from guppyalgos.primitives.subroutines.qft.qft import iqft`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/qft/qft.py#L36).

```python
def iqft[n_iqft: nat](qs: array[qubit, n_iqft]) -> None:
```

In-place inverse quantum Fourier transform on qs.

Args:
    qs: Qubit register to perform the IQFT on.

Returns:
    None

Kind: `@guppy`.


## `guppyalgos.primitives.subroutines.reflection.reflection_box`

### `reflection_box`

Import: `from guppyalgos.primitives.subroutines.reflection.reflection_box import reflection_box`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/reflection/reflection_box.py#L30).

```python
def reflection_box[n_qubits: nat, n_controls: nat](qreg: array[qubit, n_qubits], cnx_box: Function[[array[qubit, n_controls], qubit], None]) -> None:
```

Apply a Householder reflection about the all-zero state.

Kind: `@guppy`.

### `Reflection`

Import: `from guppyalgos.primitives.subroutines.reflection.reflection_box import Reflection`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/reflection/reflection_box.py#L74).

```python
class Reflection[n_qubits: nat, n_controls: nat]:
```

Guppy struct representing a reflection operator.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
cnx_method: Function[[array[qubit, n_controls], qubit], None]
```

```python
def compose(self, qreg: array[qubit, n_qubits]) -> None:
```
Apply the reflection operator :math:`R`.

Args:
    qreg: The qubit register on which to apply the reflection.

### `cntrl_reflection_box`

Import: `from guppyalgos.primitives.subroutines.reflection.reflection_box import cntrl_reflection_box`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/reflection/reflection_box.py#L105).

```python
def cntrl_reflection_box[n_qubits: nat](control: qubit, qreg: array[qubit, n_qubits], cnx_box: Function[[array[qubit, n_qubits], qubit], None]) -> None:
```

Apply an externally controlled reflection about the all-zero state.

Args:
    control: External control, active on :math:`\lvert 1\rangle`.
    qreg: Register reflected about :math:`\lvert 0^n\rangle` when the
        external control is active.
    cnx_box: Decomposition of an ``n_qubits``-controlled :math:`X`, used
        to implement the multi-controlled :math:`Z`.

Kind: `@guppy`.

### `ReflectionCntrl`

Import: `from guppyalgos.primitives.subroutines.reflection.reflection_box import ReflectionCntrl`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/reflection/reflection_box.py#L149).

```python
class ReflectionCntrl[n_qubits: nat]:
```

Externally controlled reflection about an all-zero register state.

Attributes:
    cnx_method: Decomposition of an ``n_qubits``-controlled :math:`X`
        used by the controlled reflection.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
cnx_method: Function[[array[qubit, n_qubits], qubit], None]
```

```python
def compose(self, control: qubit, qreg: array[qubit, n_qubits]) -> None:
```
Apply the controlled all-zero reflection in place.

Args:
    control: External control, active on :math:`\lvert 1\rangle`.
    qreg: Register reflected about :math:`\lvert 0^n\rangle` when
        ``control`` is active.


## `guppyalgos.primitives.subroutines.swap.swapup`

### `swapup_linear_qubit`

Import: `from guppyalgos.primitives.subroutines.swap.swapup import swapup_linear_qubit`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/swap/swapup.py#L69).

```python
def swapup_linear_qubit[n_index_qubits: nat, n_state_qubits: nat](index_qreg: array[qubit, n_index_qubits], state_qreg: array[qubit, n_state_qubits]) -> None:
```

Move ``state_qreg[x]`` to ``state_qreg[0]`` with the linear SwapUp.

Kind: `@guppy(daggerable=True)`.

### `swapup_linear_register`

Import: `from guppyalgos.primitives.subroutines.swap.swapup import swapup_linear_register`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/swap/swapup.py#L101).

```python
def swapup_linear_register[n_index_qubits: nat, width: nat, n_state_registers: nat](index_qreg: array[qubit, n_index_qubits], state_qregs: array[array[qubit, width], n_state_registers]) -> None:
```

Move ``state_qreg[x]`` to ``state_qreg[0]`` for little-endian ``x``.

Kind: `@guppy(daggerable=True)`.

### `swapup_linear`

Import: `from guppyalgos.primitives.subroutines.swap.swapup import swapup_linear`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/swap/swapup.py#L124).

```python
def swapup_linear() -> None:
```

Move the index-selected qubit or state register to position zero.

Kind: `@guppy.overload(swapup_linear_qubit, swapup_linear_register)`.


## `guppyalgos.primitives.subroutines.teleport.quantum_teleportation`

### `quantum_teleportation`

Import: `from guppyalgos.primitives.subroutines.teleport.quantum_teleportation import quantum_teleportation`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/subroutines/teleport/quantum_teleportation.py#L14).

```python
def quantum_teleportation[n: nat](src: array[qubit, n] @ owned, out: array[qubit, n]) -> None:
```

Implement quantum teleportation from one register to another.

Args:
    src (array[qubit, n]): Array of qubits from where to extract the information.
    out (array[qubit, n]): Array of qubits from where to transfer the information.

Kind: `@guppy`.


## Host-side ladder type aliases

`guppyalgos.primitives.subroutines.ladders.toffoli_ladder` also defines `LabeledIndex = tuple[int, int]`, `IndexTriple = tuple[int, int, int]`, and `LabeledIndexTriple = tuple[LabeledIndex, LabeledIndex, LabeledIndex]`. These describe Python index plans, not executable quantum gates.
