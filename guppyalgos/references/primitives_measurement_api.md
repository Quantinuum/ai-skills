# Measurement API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.measurement.pauli`

### `PauliObservableExpectationEstimate`

Import: `from guppyalgos.primitives.measurement.pauli import PauliObservableExpectationEstimate`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/pauli.py#L31).

```python
class PauliObservableExpectationEstimate:
```

Statistics for a real Pauli observable.

Kind: Python class.

Fields / enum members (struct constructor arguments follow field order):
```python
expectation: float
variance: float
standard_error: float
term_estimates: dict[str, BinaryShotEstimate]
```

```python
def print_terms(self, file: TextIO | None=None) -> None:
```
Print a formatted table of per-term estimates.

### `estimate_pauli_observable_expectation_from_binary_samples`

Import: `from guppyalgos.primitives.measurement.pauli import estimate_pauli_observable_expectation_from_binary_samples`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/pauli.py#L82).

```python
def estimate_pauli_observable_expectation_from_binary_samples(operator: zqp.RealTermSum, pauli_samples: Mapping[str, Sequence[bool] | Mapping[bool, int]]) -> PauliObservableExpectationEstimate:
```

Estimate statistics for a real (hermitian) Pauli observable from binary samples.

Kind: Python host function/factory.

### `estimate_pauli_observable_expectation_from_bitstrings`

Import: `from guppyalgos.primitives.measurement.pauli import estimate_pauli_observable_expectation_from_bitstrings`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/pauli.py#L187).

```python
def estimate_pauli_observable_expectation_from_bitstrings(operator: zqp.RealTermSum, pauli_bitstrings: Mapping[str, Sequence[Sequence[bool]] | Mapping[tuple[bool, ...], int]]) -> PauliObservableExpectationEstimate:
```

Estimate a real Pauli observable from full-register bitstrings.

Kind: Python host function/factory.

### `make_hadamard_test_pauli`

Import: `from guppyalgos.primitives.measurement.pauli import make_hadamard_test_pauli`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/pauli.py#L228).

```python
def make_hadamard_test_pauli[n_q: nat](pauli_string: zqp.String, size: int) -> GuppyFunctionDefinition[[array[qubit, n_q]], None]:
```

Return a Hadamard-test program specialized to a Pauli string.

Kind: Python host function/factory.

### `make_direct_measure_pauli`

Import: `from guppyalgos.primitives.measurement.pauli import make_direct_measure_pauli`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/pauli.py#L254).

```python
def make_direct_measure_pauli[n_q: nat](measurement_structure_function: GuppyFunctionDefinition[[array[qubit, n_q]], None], size: int) -> GuppyFunctionDefinition[[array[qubit, n_q] @ owned], None]:
```

Build a full-register measurement program.

Kind: Python host function/factory.

### `make_direct_measure_pauli_simple`

Import: `from guppyalgos.primitives.measurement.pauli import make_direct_measure_pauli_simple`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/pauli.py#L276).

```python
def make_direct_measure_pauli_simple[n_q: nat](pauli_string: zqp.String, size: int) -> GuppyFunctionDefinition[[array[qubit, n_q] @ owned], None]:
```

Build a direct measurement program with per-term Z-basis rotations.

Kind: Python host function/factory.


## `guppyalgos.primitives.measurement.qft_and_measure`

### `qft_and_measure`

Import: `from guppyalgos.primitives.measurement.qft_and_measure import qft_and_measure`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/qft_and_measure.py#L24).

```python
def qft_and_measure[n_qft: nat](qs: array[qubit, n_qft]) -> array[bool, n_qft]:
```

Dynamic QFT followed by measurement.

Args:
    qs: Qubit register to perform the QFT on.

Returns:
    Measurement results in logical little-endian order.

Kind: `@guppy`.

### `iqft_and_measure`

Import: `from guppyalgos.primitives.measurement.qft_and_measure import iqft_and_measure`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/qft_and_measure.py#L74).

```python
def iqft_and_measure[n_iqft: nat](qs: array[qubit, n_iqft]) -> array[bool, n_iqft]:
```

Dynamic inverse QFT followed by measurement.

Args:
    qs: Qubit register to perform the iQFT on.

Returns:
    Measurement results in logical little-endian order.

Kind: `@guppy`.


## `guppyalgos.primitives.measurement.stats`

### `BinaryShotEstimate`

Import: `from guppyalgos.primitives.measurement.stats import BinaryShotEstimate`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/stats.py#L17).

```python
class BinaryShotEstimate:
```

Frozen dataclass holding empirical statistics from finite shots.

Kind: Python class.

Fields / enum members (struct constructor arguments follow field order):
```python
expectation: float
variance: float
standard_error: float
shots: int
positive_shots: int
negative_shots: int
```

### `estimate_expectation_from_binary_samples`

Import: `from guppyalgos.primitives.measurement.stats import estimate_expectation_from_binary_samples`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/stats.py#L64).

```python
def estimate_expectation_from_binary_samples(samples: Sequence[bool] | Mapping[bool, int]) -> BinaryShotEstimate:
```

Estimate the mean of binary measurement samples.

Kind: Python host function/factory.


## `guppyalgos.primitives.measurement.utils`

### `measure_stack`

Import: `from guppyalgos.primitives.measurement.utils import measure_stack`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/utils.py#L22).

```python
def measure_stack[n_work: nat](qs: Stack[qubit, n_work] @ owned) -> array[Option[Measurement], n_work]:
```

Measure all qubits in a stack.

Args:
    qs (Stack[qubit, n_work] @ owned): The stack of qubits to measure.

Kind: `@guppy`.

### `discard_stack`

Import: `from guppyalgos.primitives.measurement.utils import discard_stack`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/utils.py#L44).

```python
def discard_stack[n_work: nat](qs: Stack[qubit, n_work] @ owned) -> None:
```

Discard all qubits in a stack.

Args:
    qs (Stack[qubit, n_work] @ owned): The stack of qubits to discard.

Kind: `@guppy`.

### `discard_nested_array`

Import: `from guppyalgos.primitives.measurement.utils import discard_nested_array`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/measurement/utils.py#L94).

```python
def discard_nested_array[n_qubits_per_register: nat, n_registers: nat](nested_qregs: array[array[qubit, n_qubits_per_register], n_registers] @ owned) -> None:
```

Discard all qubits in a nested array of registers.

Args:
    nested_qregs: Nested array of qubit registers to discard.
    n_qubits_per_register (nat): Number of qubits in each register.
    n_registers (nat): Number of registers in the nested array.

Kind: `@guppy`.
