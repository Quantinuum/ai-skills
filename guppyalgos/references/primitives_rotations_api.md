# Rotations API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.rotations.comparator_based_rz`

### `ConstantComparator`

Import: `from guppyalgos.primitives.rotations.comparator_based_rz import ConstantComparator`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/comparator_based_rz.py#L31).

```python
class ConstantComparator[n: nat, n_ancillas: nat]:
```

A constant comparison acting on RUS and workspace registers.

Kind: `@guppy.protocol`.

```python
def compose(self, a: array[qubit, n], b: array[qubit, n_ancillas], target: qubit, k: int) -> None:
```
Compare the input register against the classical constant ``k``.

Args:
    a: The ``n``-qubit input register interpreted as an integer.
    b: The ``n_ancillas``-qubit workspace register used by the
        comparator implementation.
    target: Qubit on which to accumulate the comparison result.
    k: Classical integer against which ``a`` is compared.

### `ConstantComparatorCascade`

Import: `from guppyalgos.primitives.rotations.comparator_based_rz import ConstantComparatorCascade`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/comparator_based_rz.py#L63).

```python
class ConstantComparatorCascade[n: nat, n_ancillas: nat]:
```

Constant comparator configured with its AND operations and direction.

Kind: `@guppy.struct(frozen=True)`.

Fields / enum members (struct constructor arguments follow field order):
```python
comp_and_op: Function[[qubit, qubit, qubit], None]
uncomp_and_op: Function[[qubit, qubit, qubit], None]
dagger: bool
```

```python
def compose(self, a: array[qubit, n], b: array[qubit, n_ancillas], target: qubit, k: int) -> None:
```
Compare ``a`` against ``k``.

### `ComparatorBasedRz`

Import: `from guppyalgos.primitives.rotations.comparator_based_rz import ComparatorBasedRz`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/comparator_based_rz.py#L140).

```python
class ComparatorBasedRz[n: nat, n_ancillas: nat, ComparatorType: (ConstantComparator[n, n_ancillas], Drop)]:
```

Apply an approximate $R_z$ rotation using comparator-based RUS.

Attributes:
    comparator: Configured forward constant comparator.
    inverse_comparator: Configured inverse constant comparator.
    max_attempts: Optional cap on repeat-until-success attempts (`Some(k)` panics if exceeded; `nothing[int]()` leaves unbounded).

Kind: `@guppy.struct(frozen=True)`.

Fields / enum members (struct constructor arguments follow field order):
```python
comparator: ComparatorType
inverse_comparator: ComparatorType
max_attempts: Option[int]
```

```python
def compose(self, target: qubit, theta: angle) -> None:
```
Apply an approximate Rz rotation to ``target``.

### `comparator_based_rz_cascade`

Import: `from guppyalgos.primitives.rotations.comparator_based_rz import comparator_based_rz_cascade`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/comparator_based_rz.py#L244).

```python
def comparator_based_rz_cascade(epsilon: float, max_attempts: int | None=None) -> GuppyFunctionDefinition[[qubit, angle], None]:
```

Build a comparator-based Rz using the cascade comparator.

Args:
    epsilon: Approximation error bound in operator norm.
    max_attempts: Optional maximum number of repeat-until-success attempts before panicking.

Returns:
    A Guppy function with signature ``(target: qubit, theta: angle) -> None``.
    The returned function uses temporary AND compute and uncompute operations.

Kind: Python host function/factory.

### `n_constant_comparator_cascade_ancillas`

Import: `from guppyalgos.primitives.rotations.comparator_based_rz import n_constant_comparator_cascade_ancillas`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/comparator_based_rz.py#L279).

```python
def n_constant_comparator_cascade_ancillas(n: int) -> int:
```

Return the workspace qubits required by the cascade comparator.

Kind: Python host function/factory.

### `n_comparator_based_rz_cascade_ancillas`

Import: `from guppyalgos.primitives.rotations.comparator_based_rz import n_comparator_based_rz_cascade_ancillas`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/comparator_based_rz.py#L284).

```python
def n_comparator_based_rz_cascade_ancillas(epsilon: float) -> int:
```

Return total RUS and cascade-comparator ancillas for ``epsilon``.

Kind: Python host function/factory.


## `guppyalgos.primitives.rotations.givens_rotation`

### `givens_with_custom_rz`

Import: `from guppyalgos.primitives.rotations.givens_rotation import givens_with_custom_rz`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/givens_rotation.py#L11).

```python
def givens_with_custom_rz(rz_method: GuppyFunctionDefinition[[qubit, angle], None]) -> GuppyFunctionDefinition[[qubit, qubit, angle], None]:
```

Build a two-mode Givens rotation with a supplied RZ implementation.

Kind: Python host function/factory.


## `guppyalgos.primitives.rotations.hamming_weight_phasing`

### `hamming_weight_phase`

Import: `from guppyalgos.primitives.rotations.hamming_weight_phasing import hamming_weight_phase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/hamming_weight_phasing.py#L18).

```python
def hamming_weight_phase[n_q: nat](n: int, rz_method: GuppyFunctionDefinition[[qubit, angle], None]=rz) -> GuppyFunctionDefinition[[array[qubit, n_q], angle], None]:
```

Produce a guppy function to perform hamming weight phasing.

Kind: Python host function/factory.


## `guppyalgos.primitives.rotations.phase_gradient_givens_rotation`

### `GivensRotationPhaseGradient`

Import: `from guppyalgos.primitives.rotations.phase_gradient_givens_rotation import GivensRotationPhaseGradient`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/phase_gradient_givens_rotation.py#L24).

```python
class GivensRotationPhaseGradient[n_data_q: nat]:
```

Build a positive two-target Givens rotation by phase kickback.

Args:
    phase_gradient: Externally prepared standard little-endian phase-gradient
        register. The rotator owns and preserves this register.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
phase_gradient: array[qubit, n_data_q]
```

```python
def compose(self, data_qreg: array[qubit, n_data_q], rotation_regs: tuple[qubit, qubit]) -> None:
```
Apply the phase-gradient Givens rotation encoded by ``data_qreg``.

Args:
    data_qreg: Little-endian register encoding the integer rotation value
        ``x``. It has the same width as ``phase_gradient``.
    rotation_regs: Pair of target qubits receiving the Givens rotation with
        half-turn parameter ``2 * x / 2**n_data_q``.

```python
def daggered(self, data_qreg: array[qubit, n_data_q], rotation_regs: tuple[qubit, qubit]) -> None:
```
Undo the phase-gradient Givens rotation encoded by ``data_qreg``.

Args:
    data_qreg: Little-endian register encoding the integer rotation value
        ``x``. It has the same width as ``phase_gradient``.
    rotation_regs: Pair of target qubits receiving the inverse Givens
        rotation with half-turn parameter ``-2 * x / 2**n_data_q``.


## `guppyalgos.primitives.rotations.phase_gradient_rotation`

### `RotationPhaseGradient`

Import: `from guppyalgos.primitives.rotations.phase_gradient_rotation import RotationPhaseGradient`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/phase_gradient_rotation.py#L20).

```python
class RotationPhaseGradient[n_data_q: nat, Axis: RotationAxis]:
```

Build positive phase-gradient rotations via a controlled Gidney adder.

Args:
    phase_gradient: Externally prepared standard little-endian phase-gradient
        register. The rotator owns and preserves this register.
    axis: Guppy basis-change object that realizes the kicked-back positive
        rotation around the X, Y, or Z axis.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
phase_gradient: array[qubit, n_data_q]
axis: Axis
```

```python
def compose(self, data_qreg: array[qubit, n_data_q], rotation_target: qubit) -> None:
```
Apply the phase-gradient rotation encoded by ``data_qreg``.

Args:
    data_qreg: Little-endian register encoding the integer rotation value
        ``x``. It has the same width as ``phase_gradient``.
    rotation_target: Qubit receiving the positive axis rotation with
        half-turn parameter ``2 * x / 2**n_data_q``.

```python
def daggered(self, data_qreg: array[qubit, n_data_q], rotation_target: qubit) -> None:
```
Undo the phase-gradient rotation encoded by ``data_qreg``.

Args:
    data_qreg: Little-endian register encoding the integer rotation value
        ``x``. It has the same width as ``phase_gradient``.
    rotation_target: Qubit receiving the inverse axis rotation with
        half-turn parameter ``-2 * x / 2**n_data_q``.


## `guppyalgos.primitives.rotations.qrom_givens_cascade`

### `GivensCascadePhaseGradient`

Import: `from guppyalgos.primitives.rotations.qrom_givens_cascade import GivensCascadePhaseGradient`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/qrom_givens_cascade.py#L36).

```python
class GivensCascadePhaseGradient[n_data_q: nat, n_givens: nat, n_modes: nat]:
```

Apply a sequence of positive phase-gradient Givens rotations.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
phase_gradient: array[qubit, n_data_q]
```

```python
def compose(self, data_qregs: array[array[qubit, n_data_q], n_givens], rotation_regs: array[qubit, n_modes]) -> None:
```
Apply the loaded nearest-neighbor Givens cascade.

Args:
    data_qregs: Little-endian angle registers, one for each neighboring
        target pair in the cascade.
    rotation_regs: Rotation targets and externally prepared phase-gradient
        resource. ``data_qregs[i]`` rotates target modes ``i`` and ``i + 1``.

```python
def daggered(self, data_qregs: array[array[qubit, n_data_q], n_givens], rotation_regs: array[qubit, n_modes]) -> None:
```
Undo the loaded nearest-neighbor Givens cascade.

Args:
    data_qregs: Little-endian angle registers, one for each neighboring
        target pair in the forward cascade.
    rotation_regs: Rotation targets and externally prepared phase-gradient
        resource. ``data_qregs[i]`` inversely rotates target modes ``i`` and
        ``i + 1``.


## `guppyalgos.primitives.rotations.qrom_rotation`

### `qrom_identity`

Import: `from guppyalgos.primitives.rotations.qrom_rotation import qrom_identity`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/qrom_rotation.py#L12).

```python
def qrom_identity[IndexRegs, TargetRegs](index_regs: IndexRegs, target_regs: TargetRegs) -> None:
```

Leave QROM index and target registers unchanged.

Kind: `@guppy`.

### `Rotator`

Import: `from guppyalgos.primitives.rotations.qrom_rotation import Rotator`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/qrom_rotation.py#L20).

```python
class Rotator[TargetRegs, RotationRegs]:
```

Operation that turns a loaded QROM word into a target rotation.

Kind: `@guppy.protocol`.

```python
def compose(self, data_qreg: TargetRegs, rotation_regs: RotationRegs) -> None:
```
Apply a rotation encoded in ``data_qreg`` to ``rotation_regs``.

```python
def daggered(self, data_qreg: TargetRegs, rotation_regs: RotationRegs) -> None:
```
Apply dagger of a rotation encoded in ``data_qreg`` to ``rotation_regs``.

### `QROMRotations`

Import: `from guppyalgos.primitives.rotations.qrom_rotation import QROMRotations`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/qrom_rotation.py#L45).

```python
class QROMRotations[IndexRegs, TargetRegs, RotationRegs, RotBox: Rotator[TargetRegs, RotationRegs]]:
```

Composable QROM rotation gadget.

Args:
    qrom_compute: Callable that loads the indexed rotation data into the QROM
        target registers.
    rotation_box: Rotator struct that converts the loaded data into the requested
        target rotation.
    qrom_uncompute: Callable that restores the QROM target registers after the
        rotation.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
qrom_compute: Function[[IndexRegs, TargetRegs], None]
rotation_box: RotBox
qrom_uncompute: Function[[IndexRegs, TargetRegs], None]
```

```python
def compose(self, index_qreg: IndexRegs, data_qreg: TargetRegs, rotation_regs: RotationRegs) -> None:
```
Apply QROM compute, rotation, and QROM uncompute.

Args:
    index_qreg: The QROM index register or register bundle.
    data_qreg: The QROM target register or register bundle.
    rotation_regs: Target register shape expected by the chosen rotator.

```python
def daggered(self, index_qreg: IndexRegs, data_qreg: TargetRegs, rotation_regs: RotationRegs) -> None:
```
Apply the inverse QROM rotation in reverse operation order.

Args:
    index_qreg: The QROM index register or register bundle.
    data_qreg: The QROM target register or register bundle.
    rotation_regs: Target register shape expected by the chosen rotator.


## `guppyalgos.primitives.rotations.register_incremented_givens_rotation`

### `xx_basis_change`

Import: `from guppyalgos.primitives.rotations.register_incremented_givens_rotation import xx_basis_change`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/register_incremented_givens_rotation.py#L14).

```python
def xx_basis_change(theta: angle, q0: qubit, q1: qubit) -> None:
```

Apply ``exp(-i pi theta XX / 2)`` using a Pauli gadget.

Kind: `@guppy`.

### `GivensRotationRegisterIncremented`

Import: `from guppyalgos.primitives.rotations.register_incremented_givens_rotation import GivensRotationRegisterIncremented`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/register_incremented_givens_rotation.py#L26).

```python
class GivensRotationRegisterIncremented[n_data_q: nat]:
```

Build a positive two-target Givens rotation from data-register bits.

Kind: `@guppy.struct`.

```python
def compose(self, data_qreg: array[qubit, n_data_q], rotation_regs: tuple[qubit, qubit]) -> None:
```
Apply the register-incremented Givens rotation encoded by ``data_qreg``.

Args:
    data_qreg: Little-endian register whose bits control the fixed-point
        Givens-angle increments.
    rotation_regs: Pair of target qubits receiving the Givens rotation.

```python
def daggered(self, data_qreg: array[qubit, n_data_q], rotation_regs: tuple[qubit, qubit]) -> None:
```
Report that the inverse register-incremented rotation is unavailable.

**Unavailable:** this method raises `NotImplementedError`; do not invoke it.


## `guppyalgos.primitives.rotations.register_incremented_rotation`

### `RotationRegisterIncremented`

Import: `from guppyalgos.primitives.rotations.register_incremented_rotation import RotationRegisterIncremented`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/register_incremented_rotation.py#L16).

```python
class RotationRegisterIncremented[n_data_q: nat, Axis: RotationAxis]:
```

Build a positive register-controlled rotation from data-register bits.

Args:
    axis: Guppy basis-change object that realizes the positive rotation around
        the X, Y, or Z axis.

Kind: `@guppy.struct`.

Fields / enum members (struct constructor arguments follow field order):
```python
axis: Axis
```

```python
def compose(self, data_qreg: array[qubit, n_data_q], rotation_target: qubit) -> None:
```
Apply the register-incremented rotation encoded by ``data_qreg``.

Args:
    data_qreg: Little-endian register whose bits control the fixed-point
        rotation increments.
    rotation_target: Qubit receiving the resulting positive axis rotation.

```python
def daggered(self, data_qreg: array[qubit, n_data_q], rotation_target: qubit) -> None:
```
Report that the inverse register-incremented rotation is unavailable.

**Unavailable:** this method raises `NotImplementedError`; do not invoke it.


## `guppyalgos.primitives.rotations.repeat_until_success_arbitrary`

### `dummy_theta_resource_state`

Import: `from guppyalgos.primitives.rotations.repeat_until_success_arbitrary import dummy_theta_resource_state`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/repeat_until_success_arbitrary.py#L14).

```python
def dummy_theta_resource_state(q: qubit, theta: angle) -> None:
```

Prepare ``|0> + exp(-i * theta)|1>`` using Rz and H gates.

Args:
    q (qubit): The qubit to prepare.
    theta (angle): The angle for the Rz rotation.

Kind: `@guppy`.

### `repeat_until_success_rz`

Import: `from guppyalgos.primitives.rotations.repeat_until_success_arbitrary import repeat_until_success_rz`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/repeat_until_success_arbitrary.py#L29).

```python
def repeat_until_success_rz(theta_state_method: GuppyFunctionDefinition[[qubit, float], None]) -> GuppyFunctionDefinition[[qubit, angle], None]:
```

Repeat-until-success Rz rotation on qubit q by angle theta using ancilla qubits.

Args:
    theta_state_method (Callable[[qubit, float], None]): A function that prepares
        the ancilla qubit in the required resource state for the given angle.

Returns:
    GuppyFunctionDefinition[[qubit, float], None]: A guppy function that performs
        the repeat-until-success Rz rotation on the target qubit `q`                 by angle `theta`.

Kind: Python host function/factory.


## `guppyalgos.primitives.rotations.rotation_helper`

### `RotationAxis`

Import: `from guppyalgos.primitives.rotations.rotation_helper import RotationAxis`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/rotation_helper.py#L10).

```python
class RotationAxis:
```

Guppy object providing basis changes for a single-qubit rotation axis.

Kind: `@guppy.protocol`.

```python
def prepare_basis(self, target_q: qubit) -> None:
```
Change basis before applying the underlying ``Rz`` rotation.

```python
def restore_basis(self, target_q: qubit) -> None:
```
Undo the basis change after applying the underlying ``Rz`` rotation.

### `RotationAxisX`

Import: `from guppyalgos.primitives.rotations.rotation_helper import RotationAxisX`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/rotation_helper.py#L25).

```python
class RotationAxisX:
```

Guppy axis object realizing ``Rx`` through an ``Rz`` basis change.

Kind: `@guppy.struct`.

```python
def prepare_basis(self, target_q: qubit) -> None:
```
Rotate the target from the Z basis into the X basis.

```python
def restore_basis(self, target_q: qubit) -> None:
```
Return the target from the X basis to the Z basis.

### `RotationAxisY`

Import: `from guppyalgos.primitives.rotations.rotation_helper import RotationAxisY`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/rotation_helper.py#L40).

```python
class RotationAxisY:
```

Guppy axis object realizing ``Ry`` through an ``Rz`` basis change.

Kind: `@guppy.struct`.

```python
def prepare_basis(self, target_q: qubit) -> None:
```
Rotate the target from the Z basis into the Y basis.

```python
def restore_basis(self, target_q: qubit) -> None:
```
Return the target from the Y basis to the Z basis.

### `RotationAxisZ`

Import: `from guppyalgos.primitives.rotations.rotation_helper import RotationAxisZ`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/rotations/rotation_helper.py#L57).

```python
class RotationAxisZ:
```

Guppy axis object leaving the underlying ``Rz`` rotation unchanged.

Kind: `@guppy.struct`.

```python
def prepare_basis(self, target_q: qubit) -> None:
```
Leave the target in the Z basis.

```python
def restore_basis(self, target_q: qubit) -> None:
```
Leave the target in the Z basis.


## Prebuilt elementary Givens callable

```python
from guppyalgos.primitives.rotations.givens_rotation import givens_rotation
# Guppy callable: (q0: qubit, q1: qubit, theta: angle) -> None
```

`givens_rotation` is the preconstructed result of `givens_with_custom_rz(rz)`, not a Python factory. Call it on borrowed qubits inside Guppy. Its angle uses half-turns. This assigned public callable supplements the function/class inventory above.
