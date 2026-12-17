# Composing library oracles

The library separates classical problem construction, concrete circuit
implementations, and abstract wiring. Choose the narrowest existing composer
that expresses the requested algorithm.

## Python factories and Guppy functions

Run NumPy computations and Python factories before entering `@guppy`. Bind the
generated function to a name visible to the Guppy definition. A `@guppy.comptime`
helper is useful for embedding arrays of constants or function values; it does
not turn arbitrary Python into Guppy runtime code.

For each component record: full import, Python factory arguments (if any),
returned Guppy signature, register widths and order, zero-workspace assumptions,
and inverse call. Use the exact signature as the adapter boundary.

```python
from guppylang import guppy
from guppylang.std.builtins import Function, array, nat
from guppylang.std.quantum import qubit

@guppy
def sandwich[n: nat](
    prepare: Function[[array[qubit, n]], None],
    action: Function[[array[qubit, n]], None],
    unprepare: Function[[array[qubit, n]], None],
    register: array[qubit, n],
) -> None:
    prepare(register)
    action(register)
    unprepare(register)
```

Use `Function` from Guppy's builtins, not Python `typing.Callable`, for Guppy
function-valued arguments. Supply concrete specializations when storing generic
functions; a polymorphic function value cannot defer arbitrary specialization.
Do not add `unitary=True` merely because a mathematical operation is unitary:
the implementation may use measurement and feedforward.

## Structs are typed register bundles

An algorithm parameter called `PrepRegs` or `TargetRegs` is a complete type, not
necessarily a single array. For alias PREPARE it can include the index, coin,
alternate, comparison, and workspace registers. The PREPARE, SELECT, and inverse
must agree on that complete type. Extract and consume every linear field when
the program ends; do not leave a struct containing unused qubits.

Small adapter functions are appropriate when a supplied primitive has extra
classical arguments or a different register bundle. Keep constants in the
adapter and forward quantum registers without copying. Avoid closures inside
Guppy; use a Python factory returning a named decorated definition.

For register movement, `split_array`, `join_arrays`, `split_nested_array` and
`join_nested_arrays` live in `guppyalgos.utils.guppy.array`. Check the exact
output-size argument. `state_output(tag, register)` takes one register; join
owned arrays for a final joint snapshot, or snapshot adjacent borrowed
registers with separate tags and preserve their logical-to-physical ordering.

## Controlled and inverse versions

Prefer the library's controlled classes/factories or explicit inverse flag.
For an LCU controlled on an external qubit, use `LCUCntrl`: PREPARE and UNPREPARE
are unconditional and the SELECT oracle carries the external control. The
control-zero branch is identity only if UNPREPARE really inverts PREPARE.

`dagger=True` on a Python factory is a library option, distinct from Guppy's
`with dagger` modifier. Check the actual API: some factories regenerate inverse
circuits, others accept inverse subroutines, and measurement-assisted uncompute
cannot be synthesized by mechanically reversing gates.

## Validate the composition, not just its components

Use small inputs with independent mathematical expectations:

- Arithmetic: nonzero operands, overflow modulo `2**n`, both control values,
  and preservation of the input register.
- QROM: distinct data words at multiple addresses and target-XOR semantics;
  superposition checks when coherence is relevant.
- Preparation: amplitudes or probabilities, plus inverse recovery where valid.
- LCU: the unnormalized projected block versus `H/alpha`, including negative
  coefficients and unused padded addresses. A postselected normalized state
  alone loses the block's normalization.
- Time evolution: compare a small dense exponential, or a single commuting
  term with exact phase; specify time sign and approximation order.
- QPE: known exactly representable eigenphase, control off/on, and the bit-order
  conversion used to recover a phase or energy.

A circuit followed by its alleged inverse can share a bug, so roundtrip tests
supplement rather than replace an independent expected result. Statevector
comparisons must preserve relative phase when testing controlled operations;
discarding global phase separately for each column can hide an incorrect block.
