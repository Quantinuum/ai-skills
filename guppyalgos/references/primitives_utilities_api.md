# Utilities API

Members marked `@property` are attributes: use `finder.phi`, not
`finder.phi()`. Class and static methods retain their decorators below.

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.utils.guppy.array`

### `discard_nested_arrays`

Import: `from guppyalgos.utils.guppy.array import discard_nested_arrays`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/array.py#L11).

```python
def discard_nested_arrays[n_arrays: nat, n_qubits: nat](arrays: array[array[qubit, n_qubits], n_arrays] @ owned) -> None:
```

Discard every qubit in a nested array.

Args:
    arrays: Owned, equally sized qubit arrays to discard.

Kind: `@guppy`.

### `split_array`

Import: `from guppyalgos.utils.guppy.array import split_array`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/array.py#L27).

```python
def split_array[n: nat, T](arr_in: array[T, n] @ owned, n_a: nat @ comptime, n_b: nat @ comptime) -> tuple[array[T, 'n_a'], array[T, 'n_b']]:
```

Split an owned array into partitions of lengths `n_a` and `n_b`.

Kind: `@guppy`.

### `join_arrays`

Import: `from guppyalgos.utils.guppy.array import join_arrays`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/array.py#L50).

```python
def join_arrays[n_a: nat, n_b: nat, T](arr_a: array[T, n_a] @ owned, arr_b: array[T, n_b] @ owned, n_tot: nat @ comptime) -> array[T, 'n_tot']:
```

Join two owned arrays.

Kind: `@guppy`.

### `join_nested_arrays`

Import: `from guppyalgos.utils.guppy.array import join_nested_arrays`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/array.py#L71).

```python
def join_nested_arrays[n_per_register: nat, n_registers: nat, T](arrays: array[array[T, n_per_register], n_registers] @ owned, n_total: nat @ comptime) -> array[T, 'n_total']:
```

Join nested arrays of the same size into one flat owned array.

Kind: `@guppy`.

### `split_nested_array`

Import: `from guppyalgos.utils.guppy.array import split_nested_array`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/array.py#L92).

```python
def split_nested_array[n_total: nat, T](arr_in: array[T, n_total] @ owned, n_per_register: nat @ comptime, n_registers: nat @ comptime) -> array[array[T, 'n_per_register'], 'n_registers']:
```

Split a flat owned array into nested arrays of the same size.

Kind: `@guppy`.


## `guppyalgos.utils.guppy.gates`

### `transversal1`

Import: `from guppyalgos.utils.guppy.gates import transversal1`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L16).

```python
def transversal1[n: nat, m: nat](op: Callable[[qubit], None], qs: array[qubit, n], ignore_: array[nat, m]) -> None:
```

Apply a single qubit operator register-wise ignoring the indices in ``ignore_``.

Args:
    op: The operator to apply.
    qs: The qubit array to apply the operator to.
    ignore_: The indices to ignore.

Kind: `@guppy`.

### `transversal1_start_end`

Import: `from guppyalgos.utils.guppy.gates import transversal1_start_end`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L38).

```python
def transversal1_start_end[n: nat](op: Callable[[qubit], None], qs: array[qubit, n], start: nat, end: nat) -> None:
```

Apply a single qubit operator to register from start to end (non-inclusive).

Args:
    op: The operator to apply.
    qs: The qubit array to apply the operator to.
    start: The start index of the slice.
    end: The end index of the slice (non-inclusive).

Kind: `@guppy`.

### `transversal1_all`

Import: `from guppyalgos.utils.guppy.gates import transversal1_all`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L59).

```python
def transversal1_all[n: nat](op: Callable[[qubit], None], qs: array[qubit, n]) -> None:
```

Apply a single qubit operator register-wise.

Args:
    op: The operator to apply.
    qs: The qubit array to apply the operator to.

Kind: `@guppy`.

### `transversal2`

Import: `from guppyalgos.utils.guppy.gates import transversal2`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L72).

```python
def transversal2[n: nat, m: nat](op: Callable[[qubit, qubit], None], qs0: array[qubit, n], qs1: array[qubit, n], ignore_: array[nat, m]) -> None:
```

Apply a two qubit operator register-wise ignoring the indices in ``ignore_``.

Args:
    op: The operator to apply.
    qs0: The first qubit array to apply the operator to.
    qs1: The second qubit array to apply the operator to.
    ignore_: The indices to ignore.

Kind: `@guppy`.

### `traversal2_start_end`

Import: `from guppyalgos.utils.guppy.gates import traversal2_start_end`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L98).

```python
def traversal2_start_end[n: nat](op: Callable[[qubit, qubit], None], qs0: array[qubit, n], qs1: array[qubit, n], start: nat, end: nat) -> None:
```

Apply a two qubit operator to register from start to end (non-inclusive).

Args:
    op: The operator to apply.
    qs0: The first qubit array to apply the operator to.
    qs1: The second qubit array to apply the operator to.
    start: The start index of the slice.
    end: The end index of the slice (non-inclusive).

Kind: `@guppy`.

### `transversal2_all`

Import: `from guppyalgos.utils.guppy.gates import transversal2_all`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L121).

```python
def transversal2_all[n: nat](op: Callable[[qubit, qubit], None], qs0: array[qubit, n], qs1: array[qubit, n]) -> None:
```

Apply a two qubit operator register-wise.

Args:
    op: The operator to apply.
    qs0: The first qubit array to apply the operator to.
    qs1: The second qubit array to apply the operator to.

Kind: `@guppy`.

### `transversal`

Import: `from guppyalgos.utils.guppy.gates import transversal`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L146).

```python
def transversal() -> None:
```

Apply a single or two qubit operator register-wise.

Kind: `@guppy.overload(transversal1, transversal1_all, transversal1_start_end, transversal2, transversal2_all, traversal2_start_end)`.

### `qarray`

Import: `from guppyalgos.utils.guppy.gates import qarray`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L165).

```python
def qarray(n: nat @ comptime) -> 'array[qubit, n]':
```

Allocate a qubit array of length n.

Kind: `@guppy`.

### `apply_phase`

Import: `from guppyalgos.utils.guppy.gates import apply_phase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L172).

```python
def apply_phase(q: qubit, theta: angle) -> None:
```

Apply a phase rotation to a qubit.

Kind: `@guppy`.

### `t_state`

Import: `from guppyalgos.utils.guppy.gates import t_state`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L179).

```python
def t_state(qubit: qubit) -> None:
```

Directly generate a T state on a qubit.

Kind: `@guppy`.

### `apply_bitstring`

Import: `from guppyalgos.utils.guppy.gates import apply_bitstring`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L209).

```python
def apply_bitstring() -> None:
```

Apply bit flips to a reg according to bit_array.

Kind: `@guppy.overload(_apply_bitstring_arr, _apply_bitstring_frozen)`.

### `cswap_qubit`

Import: `from guppyalgos.utils.guppy.gates import cswap_qubit`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L216).

```python
def cswap_qubit(c: qubit, t1: qubit, t2: qubit) -> None:
```

Control swap two qubits.

Kind: `@guppy(daggerable=True)`.

### `cswap_register`

Import: `from guppyalgos.utils.guppy.gates import cswap_register`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L240).

```python
def cswap_register[n: nat](c: qubit, t1_reg: array[qubit, n], t2_reg: array[qubit, n]) -> None:
```

Control swap two registers.

Kind: `@guppy(daggerable=True)`.

### `cswap`

Import: `from guppyalgos.utils.guppy.gates import cswap`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L249).

```python
def cswap() -> None:
```

Apply a control swap between qubits or equal size registers.

Kind: `@guppy.overload(cswap_qubit, cswap_register)`.

### `ccswap_qubit`

Import: `from guppyalgos.utils.guppy.gates import ccswap_qubit`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L262).

```python
def ccswap_qubit(c0: qubit, c1: qubit, t1: qubit, t2: qubit) -> None:
```

Double-control swap two qubits using an internal work qubit.

Kind: `@guppy`.

### `ccswap_register`

Import: `from guppyalgos.utils.guppy.gates import ccswap_register`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L278).

```python
def ccswap_register[n: nat](c0: qubit, c1: qubit, t1_reg: array[qubit, n], t2_reg: array[qubit, n]) -> None:
```

Double-control swap two equal-size registers using an internal work qubit.

Kind: `@guppy`.

### `ccswap`

Import: `from guppyalgos.utils.guppy.gates import ccswap`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L294).

```python
def ccswap() -> None:
```

Apply a double-control swap between qubits or equal size registers.

Kind: `@guppy.overload(ccswap_qubit, ccswap_register)`.

### `cphase`

Import: `from guppyalgos.utils.guppy.gates import cphase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/gates.py#L307).

```python
def cphase(control: qubit, target: qubit, theta: angle) -> None:
```

Apply a controlled phase rotation (CU1).

Args:
    control: Control qubit.
    target: Target qubit.
    theta: Angle of rotation.

Returns:
    None

Kind: `@guppy`.


## `guppyalgos.utils.guppy.math`

### `get_bit`

Import: `from guppyalgos.utils.guppy.math import get_bit`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/math.py#L11).

```python
def get_bit(k: int, i: int) -> bool:
```

Extract bit i from integer k.

Args:
    k: Integer value.
    i: Bit position, where 0 is the rightmost (least significant) bit.

Returns:
    bool: True if bit i is 1, False otherwise.

Kind: `@guppy`.

### `get_bits`

Import: `from guppyalgos.utils.guppy.math import get_bits`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/math.py#L27).

```python
def get_bits(k: int, length: nat @ comptime) -> 'array[bool, length]':
```

Get the first n (little endian) bits of integer k.

Args:
    k: Integer value.
    length: length of the bitstring to be returned

Returns:
    array[bool, length]: little endian bits representing the integer k

Kind: `@guppy`.

### `floor`

Import: `from guppyalgos.utils.guppy.math import floor`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/math.py#L43).

```python
def floor(x: float) -> int:
```

Compute the largest integer less than or equal to x.

Args:
    x: Floating-point value.

Returns:
    int: Largest integer less than or equal to x.

Kind: `@guppy`.

### `tan`

Import: `from guppyalgos.utils.guppy.math import tan`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/guppy/math.py#L61).

```python
def tan(x: float) -> float:
```

Compute the tangent of x.

Args:
    x: Angle in radians.

Returns:
    float: Tangent of x.

Kind: `@guppy`.


## `guppyalgos.utils.python.analysis`

### `analyze_qubit_pauli_operator`

Import: `from guppyalgos.utils.python.analysis import analyze_qubit_pauli_operator`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/analysis.py#L25).

```python
def analyze_qubit_pauli_operator(ham_op: zqp.RealTermSum, time_step: float, prepared_state: NDArray[np.complex128] | None=None, little_endian: bool=True) -> pd.DataFrame:
```

Summarize exact and Trotterized spectra for a Pauli Hamiltonian.

Kind: Python host function/factory.

### `dominant_trotter_phase`

Import: `from guppyalgos.utils.python.analysis import dominant_trotter_phase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/analysis.py#L86).

```python
def dominant_trotter_phase(analysis: pd.DataFrame) -> tuple[float, float]:
```

Return the dominant Trotter phase and overlap from an analysis table.

Kind: Python host function/factory.

### `measurement_dataframe`

Import: `from guppyalgos.utils.python.analysis import measurement_dataframe`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/analysis.py#L92).

```python
def measurement_dataframe(result_counter: Mapping[str, int], int_bits: int=1) -> pd.DataFrame:
```

Store a measurement histogram and decoded phases as a dataframe.

Kind: Python host function/factory.

### `dominant_measured_phase`

Import: `from guppyalgos.utils.python.analysis import dominant_measured_phase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/analysis.py#L115).

```python
def dominant_measured_phase(result_counter: Mapping[str, int], int_bits: int=1) -> tuple[str, int, float]:
```

Return the dominant bitstring and its decoded phase from a histogram.

Kind: Python host function/factory.


## `guppyalgos.utils.python.angle_finder`

### `FunctionParity`

Import: `from guppyalgos.utils.python.angle_finder import FunctionParity`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L25).

```python
class FunctionParity(IntEnum):
```

Parity of function.

Kind: Python class.

Fields / enum members (struct constructor arguments follow field order):
```python
EVEN = 0
ODD = 1
NONE = 2
```

### `ChebyshevPolynomial`

Import: `from guppyalgos.utils.python.angle_finder import ChebyshevPolynomial`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L33).

```python
class ChebyshevPolynomial:
```

Chebyshev class.

Args:
    fun (Callable[[NDArray], NDArray]): vectorized function to be approximated
    degree (int): degree of the polynomial
    rtol (float): tolerance for checking normalization and parity

Kind: Python class.

```python
def __init__(self, fun: Callable[[NDArray[np.float64]], NDArray[np.float64]], degree: int, rtol: float=0.001):
```
Initialize Chebyshev object.

```python
@property
def coeffs(self) -> NDArray[np.float64]:
```
Return the coefficients.

```python
@property
def norm(self) -> np.float64:
```
Return the norm.

```python
@property
def degree(self) -> int:
```
Return the degree.

```python
@property
def parity(self) -> FunctionParity:
```
Return the parity of the function.

```python
@property
def roots(self) -> NDArray[np.float64]:
```
Return the roots.

```python
@property
def extrema(self) -> NDArray[np.float64]:
```
Return the extrema.

```python
@property
def fun(self) -> Callable[[NDArray[np.float64]], NDArray[np.float64]]:
```
Return the original function.

```python
@property
def error(self) -> np.float64:
```
Return the maximum absolute error of the polynomial approximation.

### `BaseCompilePhases`

Import: `from guppyalgos.utils.python.angle_finder import BaseCompilePhases`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L152).

```python
class BaseCompilePhases(ABC):
```

Abstract class for Phase Compilers for QSPAngleFinder.

Kind: Python class.

### `CompilerPhasesNumpy`

Import: `from guppyalgos.utils.python.angle_finder import CompilerPhasesNumpy`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L198).

```python
class CompilerPhasesNumpy(BaseCompilePhases):
```

Compiler based on numpy operations.

Kind: Python class.

```python
def __init__(self) -> None:
```
Initialize CompilerPhasesNumpy.

### `CompilerPhasesNumba`

Import: `from guppyalgos.utils.python.angle_finder import CompilerPhasesNumba`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L228).

```python
class CompilerPhasesNumba(BaseCompilePhases):
```

Compiler based on numba operations.

Kind: Python class.

```python
def __init__(self) -> None:
```
Initialize CompilerPhasesNumba.

### `QSPAngleFinder`

Import: `from guppyalgos.utils.python.angle_finder import QSPAngleFinder`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L269).

```python
class QSPAngleFinder:
```

Find QSP angles via optimization.

Args:
    d_phi (int): Degree of the QSP.
    target_polynomial (ChebyshevPolynomial):
        Target Chebyshev polynomial.
    phi_0 (NDArray[np.float64]):  Set of initial phases.
    compiler (BaseCompilePhases): Compiler used for generating the loss function.
        Availables: 'numpy' and 'numba'. Defaults to numpy.

Kind: Python class.

```python
def __init__(self, d_phi: int, target_polynomial: ChebyshevPolynomial, phi_0: NDArray[np.float64] | None=None, compiler: BaseCompilePhases=CompilerPhasesNumpy()):
```
Initialize QSPAngleFinder.

```python
@property
def phi(self) -> Sequence[float]:
```
Return the phases.

```python
@property
def target_polynomial(self) -> ChebyshevPolynomial:
```
Return the target polynomial.

```python
@property
def x_Chebyshev_roots(self) -> NDArray[np.float64]:
```
Return the roots.

```python
@property
def fun_vals(self) -> NDArray[np.complex128] | NDArray[np.float64]:
```
Return the value of the target function.

```python
@property
def norm(self) -> np.float64:
```
Return the value of the target function.

```python
@property
def compiler(self) -> BaseCompilePhases:
```
Return the compiler.

```python
@property
def opt_error(self) -> np.float64:
```
Return the optimization error.

### `qsp_phase_reflection`

Import: `from guppyalgos.utils.python.angle_finder import qsp_phase_reflection`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L447).

```python
def qsp_phase_reflection(phi_list: Sequence[float]) -> Sequence[float]:
```

QSP reflection phase convention conversion from pyqsp.

Args:
    phi_list (list[float]): The list of phases to be converted

Returns:
    np.array: The converted phases

Kind: Python host function/factory.

### `FourierPolynomial`

Import: `from guppyalgos.utils.python.angle_finder import FourierPolynomial`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L471).

```python
class FourierPolynomial:
```

Fourier class representing a Fourier Polynomial.

Args:
    coeffs (dict): dictionary of coefficients.
    d_max (Optional[int]): maximum degree.
    d_min (int): minimum degree.
    rtol (float): tolerance for checking normalization.

Kind: Python class.

```python
def __init__(self, coeffs: dict[int, np.complex128], d_max: int | None=None, d_min: int=0, rtol: float=0.001):
```
Initialize Fourier class.

```python
@property
def coeffs(self) -> dict[int, np.complex128]:
```
Return dict of coefficients.

```python
@property
def coeffs_list(self) -> NDArray[np.complex128]:
```
Return list of coefficients.

```python
@property
def d_max(self) -> int:
```
Return maximum degree.

```python
@property
def d_min(self) -> int:
```
Return minimum degree.

```python
@property
def norm(self) -> float:
```
Return norm of function.

```python
def eval_mat(self, mat: NDArray[np.float64]) -> NDArray[np.complex128]:
```
Given matrix mat, evaluates mat * pi.

### `GQSPAngleFinder`

Import: `from guppyalgos.utils.python.angle_finder import GQSPAngleFinder`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/angle_finder.py#L561).

```python
class GQSPAngleFinder:
```

Find GQSP angles via exact methods.

Args:
    target_polynomial (FourierPolynomial): Target Fourier series.

Kind: Python class.

```python
def __init__(self, target_polynomial: FourierPolynomial):
```
Initialize GQSPAngleFinder.

```python
@property
def degree(self) -> int:
```
Return the degree.

```python
@property
def target_polynomial(self) -> FourierPolynomial:
```
Return the target polynomial.

```python
@property
def complementary_polynomial(self) -> FourierPolynomial:
```
Return the complementary polynomial.

```python
@property
def phase_factors(self) -> NDArray[np.float64]:
```
Return the phases.

```python
@property
def G_roots(self) -> NDArray[np.complex128]:
```
Return roots of the Laurent poly sorted by increasing magn.

```python
@property
def prefactor(self) -> np.float64:
```
Return the prefactor of the Laurent poly, must be real.


## `guppyalgos.utils.python.binary`

### `int_to_bits`

Import: `from guppyalgos.utils.python.binary import int_to_bits`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/binary.py#L6).

```python
def int_to_bits(integer: int, length: int, *, signed=False) -> list[bool]:
```

Convert an integer to a little-endian bit string of input length.

Args:
    integer (int): The integer to convert.
    length (int): The length of the resulting bit string.
    signed (bool): Flag to represent signed vs unsigned ints.

Returns:
    list[bool]: A list of boolean values representing the bit string.
    When signed gives the twos-complement, where bits[-1] is the sign bit.

Kind: Python host function/factory.

### `bits_to_int`

Import: `from guppyalgos.utils.python.binary import bits_to_int`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/binary.py#L30).

```python
def bits_to_int(bits: list[bool], *, signed: bool=False) -> int:
```

Interpret ``bits`` as a little-endian integer.

Args:
    bits: Little-endian bit string. When ``signed`` is true, the final bit is
        interpreted as the sign bit of a two's-complement integer.
    signed: Whether to decode a signed two's-complement integer.

Returns:
    The integer represented by ``bits``.

Kind: Python host function/factory.

### `float_to_fixed_point`

Import: `from guppyalgos.utils.python.binary import float_to_fixed_point`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/binary.py#L48).

```python
def float_to_fixed_point(value: float, frac_bits: int, int_bits: int=0) -> list[bool]:
```

Convert a float to a fixed-point binary representation.

Args:
    value: Unsigned value to encode.
    frac_bits: Number of bits below the radix point.
    int_bits: Number of bits above the radix point.

Returns:
    Little-endian fixed-point bit string.

Kind: Python host function/factory.

### `fixed_point_to_float`

Import: `from guppyalgos.utils.python.binary import fixed_point_to_float`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/binary.py#L83).

```python
def fixed_point_to_float(bits: Sequence[bool], int_bits: int=0) -> float:
```

Convert an unsigned fixed-point bit string to a float.

Args:
    bits: Fixed-point bit string.
    int_bits: Number of bits above the radix point.

Returns:
    The decoded unsigned fixed-point value.

Kind: Python host function/factory.


## `guppyalgos.utils.python.phase`

### `binary_fraction`

Import: `from guppyalgos.utils.python.phase import binary_fraction`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/phase.py#L8).

```python
def binary_fraction(readout: list[bool]) -> float:
```

Convert bits into a QPE-style fraction number [0, 2).

Kind: Python host function/factory.

### `phase_to_energy_qpe`

Import: `from guppyalgos.utils.python.phase import phase_to_energy_qpe`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/phase.py#L13).

```python
def phase_to_energy_qpe(phase: float, total_time: float, phase_wraps: int=0) -> float:
```

Convert a QPE phase into an energy for ``U(t) = e^{-i \pi t H / 2}``.

Kind: Python host function/factory.

### `phase_to_energy_qubitized_qpe`

Import: `from guppyalgos.utils.python.phase import phase_to_energy_qubitized_qpe`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/phase.py#L23).

```python
def phase_to_energy_qubitized_qpe(phase: float, normalization: float) -> float:
```

Convert a qubitization walk phase to its encoded operator energy.

Kind: Python host function/factory.

### `phase_distance_mod_2`

Import: `from guppyalgos.utils.python.phase import phase_distance_mod_2`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/phase.py#L28).

```python
def phase_distance_mod_2(phase_a: float, phase_b: float) -> float:
```

Return the shortest distance between two phases on the circle ``[0, 2)``.

Kind: Python host function/factory.


## `guppyalgos.utils.python.trotter`

### `trotter_step_matrix`

Import: `from guppyalgos.utils.python.trotter import trotter_step_matrix`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/trotter.py#L16).

```python
def trotter_step_matrix(ham_op: zqp.RealTermSum, time_step: float, little_endian: bool=True) -> NDArray[np.complex128]:
```

Return the one-step first-order Trotter unitary matrix.

Args:
    ham_op: Pauli Hamiltonian to exponentiate term-by-term.
    time_step: Dimensionless Trotter time step.
    little_endian: Whether the underlying matrix convention is little-endian.

Returns:
    The dense unitary matrix for one first-order Trotter step.

Kind: Python host function/factory.

### `trotterized_eigenphases`

Import: `from guppyalgos.utils.python.trotter import trotterized_eigenphases`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/trotter.py#L51).

```python
def trotterized_eigenphases(ham_op: zqp.RealTermSum, time_step: float, little_endian: bool=True) -> tuple[NDArray[np.float64], NDArray[np.complex128]]:
```

Return sorted one-step Trotter eigenphases and eigenvectors.

Args:
    ham_op: Pauli Hamiltonian to diagonalize through the Trotter step.
    time_step: Dimensionless Trotter time step.
    little_endian: Whether the underlying matrix convention is little-endian.

Returns:
    A tuple of the sorted eigenphases in ``[0, 2)`` and the corresponding
    eigenvectors as columns.

Kind: Python host function/factory.

### `dominant_trotterized_eigenphase`

Import: `from guppyalgos.utils.python.trotter import dominant_trotterized_eigenphase`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/trotter.py#L78).

```python
def dominant_trotterized_eigenphase(ham_op: zqp.RealTermSum, time_step: float, prepared_state: NDArray[np.complex128], little_endian: bool=True) -> tuple[float, float]:
```

Return the Trotter eigenphase with the largest overlap to a state.

Args:
    ham_op: Pauli Hamiltonian whose Trotter step is analyzed.
    time_step: Dimensionless Trotter time step.
    prepared_state: State vector to project onto the Trotter eigenbasis.
    little_endian: Whether the underlying matrix convention is little-endian.

Returns:
    The dominant eigenphase and the corresponding overlap probability.

Kind: Python host function/factory.


## `guppyalgos.utils.python.warnings`

### `QuantumEfficiencyWarning`

Import: `from guppyalgos.utils.python.warnings import QuantumEfficiencyWarning`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/utils/python/warnings.py#L4).

```python
class QuantumEfficiencyWarning(Warning):
```

Warning for obvious circuit inefficiencies.

Kind: Python class.


## Explicitly exported advanced borrow helpers

The utility package explicitly exports `_unsafe_array_borrow` and `_unsafe_array_unborrow` despite their underscore names. These are part of export coverage but should not be the default application interface. Import from `guppyalgos.utils` or `guppyalgos.utils.guppy.unsafe_borrow`.

```python
def _unsafe_array_borrow[n: nat](qs: array[qubit, n]) -> array[qubit, n]:
    ...
def _unsafe_array_unborrow[n: nat](empty_target: array[qubit, n], borrowed_arr: array[qubit, n] @ owned) -> None:
    ...
```

Borrow removes every element from `qs`, leaving its storage invalid until restored, and returns the owned qubits. Use that returned array without leaking, consuming, or reborrowing its elements, then pass it to `_unsafe_array_unborrow` with the exact original emptied array. Unborrow checks that each target slot is empty and each returned element is present before restoring it. Every control-flow path must restore the original storage before subsequent access; ordinary Guppy borrowing or owned split/join is preferable. Private slice helpers also exist in the defining module and enforce that prefix/middle/suffix sizes sum to the original length; they are implementation internals rather than application-level array slicing.
