# Arithmetic API

Snapshot `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. See [composition contracts](primitives_composition.md) for conventions and known limitations. `@owned` arguments are consumed; otherwise Guppy arguments borrow by default. Python factories run before the quantum entrypoint. Names with `@guppy.require` are protocols, not executable implementations.

## `guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro`

### `adder_ripple_cuccaro_mod`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import adder_ripple_cuccaro_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L293).

```python
def adder_ripple_cuccaro_mod[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply an optimized modular Cuccaro ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.

Kind: `@guppy`.

### `adder_ripple_cuccaro_mod_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import adder_ripple_cuccaro_mod_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L382).

```python
def adder_ripple_cuccaro_mod_dagger[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply the inverse of the Cuccaro ripple-carry modular adder circuit.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.

Kind: `@guppy`.

### `adder_ripple_cuccaro_carry_out`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import adder_ripple_cuccaro_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L481).

```python
def adder_ripple_cuccaro_carry_out[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply an optimized Cuccaro ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.
    carry_out (qubit): Qubit that is flipped if the addition produces a final carry
        out.

Kind: `@guppy`.

### `adder_ripple_cuccaro_carry_out_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import adder_ripple_cuccaro_carry_out_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L695).

```python
def adder_ripple_cuccaro_carry_out_dagger[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply the inverse of the Cuccaro ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    carry_out (qubit): Carry/borrow qubit to uncompute.

Kind: `@guppy`.

### `cntrl_adder_ripple_cuccaro_mod`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import cntrl_adder_ripple_cuccaro_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L731).

```python
def cntrl_adder_ripple_cuccaro_mod[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a controlled optimized modular Cuccaro ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.

Kind: `@guppy`.

### `cntrl_adder_ripple_cuccaro_mod_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import cntrl_adder_ripple_cuccaro_mod_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L819).

```python
def cntrl_adder_ripple_cuccaro_mod_dagger[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply the inverse of the controlled optimized modular Cuccaro ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n when ctrl is |1>;
        unchanged when ctrl is |0>.

Kind: `@guppy`.

### `cntrl_adder_ripple_cuccaro_carry_out`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import cntrl_adder_ripple_cuccaro_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L911).

```python
def cntrl_adder_ripple_cuccaro_carry_out[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply a controlled optimized Cuccaro ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.
    carry_out (qubit): Qubit that is flipped if the addition produces a final carry
        out.

Kind: `@guppy`.

### `cntrl_adder_ripple_cuccaro_carry_out_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_cuccaro import cntrl_adder_ripple_cuccaro_carry_out_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_cuccaro.py#L1110).

```python
def cntrl_adder_ripple_cuccaro_carry_out_dagger[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply the inverse of the controlled Cuccaro ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    carry_out (qubit): Carry/borrow qubit to uncompute.

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney`

### `adder_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import adder_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L254).

```python
def adder_ripple_gidney_mod[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a modular Gidney ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.

Kind: `@guppy`.

### `adder_ripple_gidney_mod_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import adder_ripple_gidney_mod_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L304).

```python
def adder_ripple_gidney_mod_dagger[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply the inverse of the modular Gidney ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.

Kind: `@guppy`.

### `adder_ripple_gidney_carry_out`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import adder_ripple_gidney_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L357).

```python
def adder_ripple_gidney_carry_out[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply a Gidney non-modular ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.
    carry_out (qubit): Qubit that is flipped if the addition produces a final carry
        out.

Kind: `@guppy`.

### `adder_ripple_gidney_carry_out_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import adder_ripple_gidney_carry_out_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L458).

```python
def adder_ripple_gidney_carry_out_dagger[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply the dagger of the non-modular Gidney ripple-carry adder.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    carry_out (qubit): Qubit that is flipped iff the subtraction produces a
        final borrow (i.e. iff ``b < a``).

Kind: `@guppy`.

### `cntrl_adder_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import cntrl_adder_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L591).

```python
def cntrl_adder_ripple_gidney_mod[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a controlled modular Gidney ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.

Kind: `@guppy`.

### `cntrl_adder_ripple_gidney_mod_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import cntrl_adder_ripple_gidney_mod_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L648).

```python
def cntrl_adder_ripple_gidney_mod_dagger[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply the dagger of the controlled modular Gidney ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n when ctrl is |1>;
        unchanged when ctrl is |0>.

Kind: `@guppy`.

### `cntrl_adder_ripple_gidney_carry_out`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import cntrl_adder_ripple_gidney_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L701).

```python
def cntrl_adder_ripple_gidney_carry_out[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply a controlled Gidney ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg += a_reg mod 2^n.
    carry_out (qubit): Qubit that is flipped if the addition produces a final carry
        out.

Kind: `@guppy`.

### `cntrl_adder_ripple_gidney_carry_out_dagger`

Import: `from guppyalgos.primitives.arithmetic.adder.adder_ripple_gidney import cntrl_adder_ripple_gidney_carry_out_dagger`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/adder_ripple_gidney.py#L808).

```python
def cntrl_adder_ripple_gidney_carry_out_dagger[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], carry_out: qubit) -> None:
```

Apply the dagger of the controlled Gidney ripple-carry adder.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n when ctrl is |1>;
        unchanged when ctrl is |0>.
    carry_out (qubit): Qubit that is flipped iff the subtraction produces a
        final borrow (i.e. iff ``b < a``).

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.adder.bit_adders`

### `full_adder`

Import: `from guppyalgos.primitives.arithmetic.adder.bit_adders import full_adder`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/bit_adders.py#L9).

```python
def full_adder(c_in: qubit, a: qubit, b: qubit, c_out: qubit) -> None:
```

Bitwise adder, sum bit computed onto b.

Kind: `@guppy`.

### `half_adder`

Import: `from guppyalgos.primitives.arithmetic.adder.bit_adders import half_adder`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/bit_adders.py#L17).

```python
def half_adder(a: qubit, b: qubit, c_out: qubit) -> None:
```

Bitwise half-adder, sum bit computed onto b.

Kind: `@guppy`.

### `full_adder_inverse`

Import: `from guppyalgos.primitives.arithmetic.adder.bit_adders import full_adder_inverse`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/bit_adders.py#L24).

```python
def full_adder_inverse(c_in: qubit, a: qubit, b: qubit, c_out: qubit) -> None:
```

Inverse of bitwise adder, sum bit computed onto b.

Kind: `@guppy`.

### `half_adder_inverse`

Import: `from guppyalgos.primitives.arithmetic.adder.bit_adders import half_adder_inverse`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/adder/bit_adders.py#L32).

```python
def half_adder_inverse(a: qubit, b: qubit, c_out: qubit) -> None:
```

Inverse of bitwise half-adder, sum bit computed onto b.

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.comparator.comparator_ripple_cuccaro`

### `partial_comparator_ripple_cuccaro`

Import: `from guppyalgos.primitives.arithmetic.comparator.comparator_ripple_cuccaro import partial_comparator_ripple_cuccaro`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/comparator/comparator_ripple_cuccaro.py#L86).

```python
def partial_comparator_ripple_cuccaro[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], target: qubit, ancilla: qubit, inverse: bool, uncompute_target: bool) -> None:
```

Apply one half of a complement-based Cuccaro ripple-carry comparator.

Args:
    a_reg (array[qubit, n]): Register containing ``a``. Unchanged by the
        operation.
    b_reg (array[qubit, n]): Register containing ``b``. Unchanged by the
        operation.
    target (qubit): Target qubit into which the comparison result is computed.
        It is flipped iff ``b < a``.
    ancilla: Workspace qubit shared between the two halves. It must start
        in ``|0>`` before the forward half and is restored to ``|0>``
        after the inverse half.
    inverse: If ``False``, apply the forward half. If ``True``, complete
        the uncomputation of the forward half.
    uncompute_target: If ``True``, uncompute the target when ``inverse``
        is ``True``.

Kind: `@guppy`.

### `comparator_ripple_cuccaro`

Import: `from guppyalgos.primitives.arithmetic.comparator.comparator_ripple_cuccaro import comparator_ripple_cuccaro`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/comparator/comparator_ripple_cuccaro.py#L222).

```python
def comparator_ripple_cuccaro[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], target: qubit) -> None:
```

Compare two integers using complement-based Cuccaro ripple-carry subtraction.

Args:
    a_reg (array[qubit, n]): Register containing ``a``. Unchanged by the
        operation.
    b_reg (array[qubit, n]): Register containing ``b``. Unchanged by the
        operation.
    target (qubit): Target qubit into which the comparison result is computed.
        It is flipped iff ``a < b``.

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.comparator.comparator_vandaele`

### `comparator_vandaele`

Import: `from guppyalgos.primitives.arithmetic.comparator.comparator_vandaele import comparator_vandaele`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/comparator/comparator_vandaele.py#L18).

```python
def comparator_vandaele(n: int) -> GuppyFunctionDefinition:
```

Ancilla-free comparator with linear gate count and logarithmic depth.

Args:
    n: Number of bits of each register.

Returns:
    A Guppy function implementing the ancilla-free comparator.

Kind: Python host function/factory.


## `guppyalgos.primitives.arithmetic.exponentiator.exponentiator_ripple_gidney`

### `exponentiator_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.exponentiator.exponentiator_ripple_gidney import exponentiator_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/exponentiator/exponentiator_ripple_gidney.py#L74).

```python
def exponentiator_ripple_gidney_mod[n_exponent: nat, n_output: nat](exponent_reg: array[qubit, n_exponent], output_reg: array[qubit, n_output], base: int @ comptime) -> None:
```

Multiply the output register by ``base^exponent`` modulo ``2**n_output``.

Args:
    exponent_reg: Quantum register holding the exponent.
    output_reg: Quantum register to store the result. Typically initialized to
        ``|1⟩``.
    base: Classical base to be exponentiated.

Raises:
    ValueError: If the base is negative or even.

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.hamming_weight`

### `num_hamming_weight_bits`

Import: `from guppyalgos.primitives.arithmetic.hamming_weight import num_hamming_weight_bits`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/hamming_weight.py#L129).

```python
def num_hamming_weight_bits(n: int) -> int:
```

Get number of bits required to represent the hamming weight of n bits.

Kind: Python host function/factory.

### `hamming_weight_func`

Import: `from guppyalgos.primitives.arithmetic.hamming_weight import hamming_weight_func`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/hamming_weight.py#L137).

```python
def hamming_weight_func[n_q: nat, logn_q: nat, nmlogn_q: nat](n: int) -> GuppyFunctionDefinition[[array[qubit, n_q]], tuple[array[qubit, logn_q], array[qubit, nmlogn_q]]]:
```

Produce a guppy function for computing the hamming weight of a register.

Kind: Python host function/factory.

### `hamming_weight_func_inv`

Import: `from guppyalgos.primitives.arithmetic.hamming_weight import hamming_weight_func_inv`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/hamming_weight.py#L211).

```python
def hamming_weight_func_inv[n_q: nat, logn_q: nat, nmlogn_q: nat](n: int) -> GuppyFunctionDefinition[[array[qubit, n_q], array[qubit, logn_q], array[qubit, nmlogn_q]], None]:
```

Produce a guppy function for uncomputing the hamming weight of a register.

Kind: Python host function/factory.


## `guppyalgos.primitives.arithmetic.incrementer.incrementer_cca`

### `cat_cca`

Import: `from guppyalgos.primitives.arithmetic.incrementer.incrementer_cca import cat_cca`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/incrementer_cca.py#L36).

```python
def cat_cca(q0: qubit, q1: qubit, target: qubit) -> None:
```

Catalyze a conditionally clean ancilla.

Kind: `@guppy`.

### `required_clean_ancillas`

Import: `from guppyalgos.primitives.arithmetic.incrementer.incrementer_cca import required_clean_ancillas`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/incrementer_cca.py#L84).

```python
def required_clean_ancillas(n_qubits: int) -> int:
```

Return the clean-ancilla count required by the recursive CCA construction.

Kind: Python host function/factory.

### `cca_incrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.incrementer_cca import cca_incrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/incrementer_cca.py#L1095).

```python
def cca_incrementer[n_q: nat](q: array[qubit, n_q]) -> None:
```

Increment ``q`` using the required number of clean CCA ancillas.

Kind: `@guppy`.

### `cca_decrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.incrementer_cca import cca_decrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/incrementer_cca.py#L1197).

```python
def cca_decrementer[n_q: nat](q: array[qubit, n_q]) -> None:
```

Decrement ``q`` using the inverse CCA incrementer construction.

Kind: `@guppy`.

### `cntrl_cca_incrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.incrementer_cca import cntrl_cca_incrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/incrementer_cca.py#L1241).

```python
def cntrl_cca_incrementer[n_q: nat](control: qubit, q: array[qubit, n_q]) -> None:
```

Call the controlled CCA-based incrementer.

Kind: `@guppy`.

### `cntrl_cca_decrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.incrementer_cca import cntrl_cca_decrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/incrementer_cca.py#L1325).

```python
def cntrl_cca_decrementer[n_q: nat](control: qubit, q: array[qubit, n_q]) -> None:
```

Call the controlled CCA-based decrementer.

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer`

### `linear_depth_incrementer_1`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import linear_depth_incrementer_1`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L61).

```python
def linear_depth_incrementer_1[n_q: nat](q: array[qubit, n_q]) -> None:
```

Call the incrementer using the full register range.

Kind: `@guppy`.

### `linear_depth_incrementer_2`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import linear_depth_incrementer_2`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L70).

```python
def linear_depth_incrementer_2[n_q: nat](q: array[qubit, n_q], max_value: int) -> None:
```

Increment a little-endian register using a linear staircase of toffolis.

Args:
    q (array[qubit, n_q]): qubit array to increment
    max_value (int): maximum value held on q at the time this function is called.
        If $max_value < 2^n_q$ then the circuit can be optimized to use fewer
        toffolis.

Kind: `@guppy`.

### `linear_depth_incrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import linear_depth_incrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L104).

```python
def linear_depth_incrementer() -> None:
```

Support incrementer calls with or without `max_value`.

Kind: `@guppy.overload(linear_depth_incrementer_1, linear_depth_incrementer_2)`.

### `cntrl_linear_depth_incrementer_1`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import cntrl_linear_depth_incrementer_1`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L111).

```python
def cntrl_linear_depth_incrementer_1[n_q: nat](control: qubit, q: array[qubit, n_q]) -> None:
```

Call the controlled incrementer using the full register range.

Kind: `@guppy`.

### `cntrl_linear_depth_incrementer_2`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import cntrl_linear_depth_incrementer_2`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L121).

```python
def cntrl_linear_depth_incrementer_2[n_q: nat](control: qubit, q: array[qubit, n_q], max_value: int) -> None:
```

Increment a quantum register iff a control qubit is 1.

Args:
    control (qubit): control qubit
    q (array[qubit, n_q]): qubit array to increment
    max_value (int): maximum value held on q at the time this function is called.
        If $max_value < 2^n_q$ then the circuit can be optimized to use fewer
        toffolis.

Kind: `@guppy`.

### `cntrl_linear_depth_incrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import cntrl_linear_depth_incrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L155).

```python
def cntrl_linear_depth_incrementer() -> None:
```

Overloaded function to support different signatures.

Kind: `@guppy.overload(cntrl_linear_depth_incrementer_1, cntrl_linear_depth_incrementer_2)`.

### `linear_depth_decrementer_1`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import linear_depth_decrementer_1`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L162).

```python
def linear_depth_decrementer_1[n_q: nat](q: array[qubit, n_q]) -> None:
```

Call the decrementer using the full register range.

Kind: `@guppy`.

### `linear_depth_decrementer_2`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import linear_depth_decrementer_2`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L171).

```python
def linear_depth_decrementer_2[n_q: nat](q: array[qubit, n_q], max_value: int) -> None:
```

Decrement a little-endian register via X-increment-X.

Args:
    q (array[qubit, n_q]): qubit array to decrement
    max_value (int): maximum value held on q at the time this function is called.

Kind: `@guppy`.

### `linear_depth_decrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import linear_depth_decrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L192).

```python
def linear_depth_decrementer() -> None:
```

Support decrementer calls with or without `max_value`.

Kind: `@guppy.overload(linear_depth_decrementer_1, linear_depth_decrementer_2)`.

### `cntrl_linear_depth_decrementer_1`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import cntrl_linear_depth_decrementer_1`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L199).

```python
def cntrl_linear_depth_decrementer_1[n_q: nat](control: qubit, q: array[qubit, n_q]) -> None:
```

Call the controlled decrementer using the full register range.

Kind: `@guppy`.

### `cntrl_linear_depth_decrementer_2`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import cntrl_linear_depth_decrementer_2`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L209).

```python
def cntrl_linear_depth_decrementer_2[n_q: nat](control: qubit, q: array[qubit, n_q], max_value: int) -> None:
```

Decrement a quantum register iff a control qubit is 1.

Args:
    control (qubit): control qubit
    q (array[qubit, n_q]): qubit array to decrement
    max_value (int): maximum value held on q at the time this function is called.

Kind: `@guppy`.

### `cntrl_linear_depth_decrementer`

Import: `from guppyalgos.primitives.arithmetic.incrementer.linear_depth_incrementer import cntrl_linear_depth_decrementer`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/incrementer/linear_depth_incrementer.py#L232).

```python
def cntrl_linear_depth_decrementer() -> None:
```

Support controlled decrementer calls with or without `max_value`.

Kind: `@guppy.overload(cntrl_linear_depth_decrementer_1, cntrl_linear_depth_decrementer_2)`.


## `guppyalgos.primitives.arithmetic.multiplier.multiplier_ripple_gidney`

### `multiplier_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.multiplier.multiplier_ripple_gidney import multiplier_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/multiplier/multiplier_ripple_gidney.py#L83).

```python
def multiplier_ripple_gidney_mod[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], product: array[qubit, n]) -> None:
```

Add the product of ``a_reg`` and ``b_reg`` into ``product`` modulo ``2**n``.

Args:
    a_reg: Multiplicand register.
    b_reg: Multiplier register. Each bit controls the corresponding shifted
        addend.
    product: Accumulator register, updated modulo ``2**n``.

Kind: `@guppy`.

### `cntrl_multiplier_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.multiplier.multiplier_ripple_gidney import cntrl_multiplier_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/multiplier/multiplier_ripple_gidney.py#L116).

```python
def cntrl_multiplier_ripple_gidney_mod[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], product: array[qubit, n]) -> None:
```

Conditionally multiply ``a_reg`` by ``b_reg`` into ``product`` modulo ``2**n``.

Args:
    ctrl: Global control qubit.
    a_reg: Multiplicand register.
    b_reg: Multiplier register. Each bit controls the corresponding shifted
        addend.
    product: Accumulator register, updated modulo ``2**n``.

Kind: `@guppy`.

### `multiplier_ripple_gidney_mod_in_place`

Import: `from guppyalgos.primitives.arithmetic.multiplier.multiplier_ripple_gidney import multiplier_ripple_gidney_mod_in_place`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/multiplier/multiplier_ripple_gidney.py#L153).

```python
def multiplier_ripple_gidney_mod_in_place[n: nat](a_reg: array[qubit, n], b: int @ comptime) -> None:
```

Multiply ``a_reg`` by the odd classical constant ``b`` in-place.

Args:
    a_reg: Register modified in-place.
    b: Odd classical multiplier.

Raises:
    ValueError: If ``b`` is even.

Kind: `@guppy`.

### `cntrl_multiplier_ripple_gidney_mod_in_place`

Import: `from guppyalgos.primitives.arithmetic.multiplier.multiplier_ripple_gidney import cntrl_multiplier_ripple_gidney_mod_in_place`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/multiplier/multiplier_ripple_gidney.py#L195).

```python
def cntrl_multiplier_ripple_gidney_mod_in_place[n: nat](ctrl: qubit, a_reg: array[qubit, n], b: int @ comptime) -> None:
```

Conditionally multiply ``a_reg`` by the odd classical constant ``b`` in-place.

Args:
    ctrl: Control qubit.
    a_reg: Register modified in-place when ``ctrl`` is set.
    b: Odd classical multiplier.

Raises:
    ValueError: If ``b`` is even.

Kind: `@guppy`.


## `guppyalgos.primitives.arithmetic.subtractor.subtractors`

### `subtractor_ripple_cuccaro_mod`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import subtractor_ripple_cuccaro_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L27).

```python
def subtractor_ripple_cuccaro_mod[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a Cuccaro ripple-carry modular subtraction circuit.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.

Kind: `@guppy`.

### `subtractor_ripple_cuccaro_carry_out`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import subtractor_ripple_cuccaro_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L58).

```python
def subtractor_ripple_cuccaro_carry_out[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], borrow_out: qubit) -> None:
```

Apply a Cuccaro ripple-carry subtraction circuit.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    borrow_out (qubit): Clean output qubit receiving the final borrow bit.
        This is flipped iff b < a.

Kind: `@guppy`.

### `cntrl_subtractor_ripple_cuccaro_mod`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import cntrl_subtractor_ripple_cuccaro_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L94).

```python
def cntrl_subtractor_ripple_cuccaro_mod[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a controlled Cuccaro ripple-carry modular subtraction circuit.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.

Kind: `@guppy`.

### `cntrl_subtractor_ripple_cuccaro_carry_out`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import cntrl_subtractor_ripple_cuccaro_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L125).

```python
def cntrl_subtractor_ripple_cuccaro_carry_out[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], borrow_out: qubit) -> None:
```

Apply a controlled Cuccaro ripple-carry subtraction circuit.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    borrow_out (qubit): Clean output qubit receiving the final borrow bit.
        This is flipped iff b < a.

Kind: `@guppy`.

### `subtractor_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import subtractor_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L165).

```python
def subtractor_ripple_gidney_mod[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a Gidney ripple-carry modular subtraction circuit.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.

Kind: `@guppy`.

### `subtractor_ripple_gidney_carry_out`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import subtractor_ripple_gidney_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L191).

```python
def subtractor_ripple_gidney_carry_out[n: nat](a_reg: array[qubit, n], b_reg: array[qubit, n], borrow_out: qubit) -> None:
```

Apply a Gidney ripple-carry subtraction circuit.

Args:
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    borrow_out (qubit): Clean output qubit receiving the final borrow bit.
        This is flipped iff b < a.

Kind: `@guppy`.

### `cntrl_subtractor_ripple_gidney_mod`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import cntrl_subtractor_ripple_gidney_mod`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L223).

```python
def cntrl_subtractor_ripple_gidney_mod[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n]) -> None:
```

Apply a controlled Gidney ripple-carry modular subtraction circuit.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.

Kind: `@guppy`.

### `cntrl_subtractor_ripple_gidney_carry_out`

Import: `from guppyalgos.primitives.arithmetic.subtractor.subtractors import cntrl_subtractor_ripple_gidney_carry_out`. [Source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/primitives/arithmetic/subtractor/subtractors.py#L248).

```python
def cntrl_subtractor_ripple_gidney_carry_out[n: nat](ctrl: qubit, a_reg: array[qubit, n], b_reg: array[qubit, n], borrow_out: qubit) -> None:
```

Apply a controlled Gidney ripple-carry subtraction circuit.

Args:
    ctrl (qubit): The control qubit.
    a_reg (array[qubit, n]): The addend register.
    b_reg (array[qubit, n]): The target register.
        Modified in-place: b_reg -= a_reg mod 2^n.
    borrow_out (qubit): Clean output qubit receiving the final borrow bit.
        This is flipped iff b < a.

Kind: `@guppy`.
