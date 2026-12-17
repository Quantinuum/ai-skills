# Verifying logical Clifford gadgets and state preparations

Applies to guppyft 0.7.2 (`quantinuum-nexus~=26.2.0`). Examples: [07_verify_clifford.py](../examples/07_verify_clifford.py),
[08_verify_state_prep.py](../examples/08_verify_state_prep.py).

`guppyft.verify` checks that a **physical implementation** (a Guppy function on n
physical qubits) acts as a given **logical semantics** (a Guppy function on k logical
qubits) on a stabilizer code. Use it before wiring a gadget into an architecture.

It runs both functions on Stim via Selene and compares canonicalised stabilizer
tableaux of their Choi states, modulo the code's stabilizers. Consequences:

- **Clifford gates and measurements only.** A `t`/`rz(non-π/2)` raises
  `SelenePanicError: ... RZ(q0=…, theta=0.785…) is not representable in stabiliser form`.
- Works for k > 1 codes, non-CSS codes, gates on one block or between two blocks, and
  implementations that use ancillas and mid-circuit measurements (QEC cycles).
- It returns `bool`. `False` means the implementation is not the logical semantics.
  It does not explain why, so build negative controls (see example 07).

## Defining a code: `StabilizerCode`

```python
from guppyft.code_def import StabilizerCode, CodeDefinitionError

STEANE = StabilizerCode.from_python_strings(
    n_physical_qubits=7, n_logical_qubits=1, distance=3,
    generators=["XXXXIII", "IXXIXXI", "IIXXIXX", "ZZZZIII", "IZZIZZI", "IIZZIZZ"],
    x_logicals=["XXXXXXX"],
    z_logicals=["ZZZZZZZ"],
)
```

- Pauli strings use the characters `I X Y Z`, with **qubit 0 leftmost**: `"ZI"` acts on
  `b[0]`. `x_logicals[i]`/`z_logicals[i]` define logical qubit i. They must commute
  with every generator, anticommute within the pair, and commute across pairs.
- `__post_init__` validation raises **`CodeDefinitionError`** (a `ValueError`) if the
  number of generators ≠ n − k, the number of logicals ≠ k, or the generators do not
  commute. **Distance and the logical-operator relations are not checked**: logicals
  such as `x="IX", z="IX"` are accepted silently. Then `code.y_logicals` raises
  `ValueError` and every verification returns `False`, even identity against a no-op.
  Double-check the logicals.
- Built-in Steane definition: `guppyft.code.steane.primitives.CODE_DEF`.
- Generators and logicals are stored as Zixy Pauli types (`zixy.qubit.pauli`). You
  rarely need to touch them directly.

## Clifford gates: `valid_clifford_implementation`

```python
from guppyft.std import LogicalBlock
from guppyft.verify import valid_clifford_implementation

valid_clifford_implementation(semantic, impl, code_def, n_impl_ancillas=None) -> bool
```

Note: `impl` is a **physical-gadget** function over `array[qubit, n]` or
`LogicalBlock[n]` (using `guppyft.code.steane.primitives`), not `steane.logical.Qubit`.

| Argument | Single block | Two blocks |
|---|---|---|
| `semantic` | `def f(q: array[qubit, k]) -> None` | `def f(a: array[qubit, k], b: array[qubit, k]) -> None` |
| `impl` | `def g(b: array[qubit, n]) -> None` or `def g(b: LogicalBlock[n]) -> None` | two such arguments |

```python
@guppy
def spec_s(q: array[qubit, 1]) -> None:
    s(q[0])

@guppy
def impl_s(b: array[qubit, 7]) -> None:
    for i in range(7):
        sdg(b[i])          # Steane logical S is transversal Sdg

valid_clifford_implementation(spec_s, impl_s, STEANE)   # True (transversal S -> False)
```

Patterns proven in example 07:

| Gadget | Code | Result |
|---|---|---|
| transversal H / CX | Steane | `True` |
| transversal **S** as logical S | Steane | `False`. Logical S is transversal **Sdg**. |
| intra-block CX as `mem_swap(b[3], b[1])` (relabelling, no gates) | CSS [[4,2,2]] | `True` |
| SWAP as transversal H | non-CSS [[4,2,2]] (`XZZX`, `ZXXZ`) | `True` |
| X error on one qubit, no correction, vs identity | Steane | `False` (negative control) |
| X error + `steane_x_qec_cycle` + `steane_z_qec_cycle` vs identity | Steane, `n_impl_ancillas=7` | `True` |

## State preparation: `valid_stabilizer_state_preparation`

```python
valid_stabilizer_state_preparation(spec, impl, code_def, n_impl_ancillas=None) -> bool
```

- `spec() -> array[qubit, k]` (or `tuple[array[qubit, k], array[qubit, k]]` for a
  state across two blocks) prepares the **logical** state.
- `impl() -> array[qubit, n] | LogicalBlock[n]` (or a 2-tuple of them) prepares the
  **physical** block(s).

```python
@guppy
def spec_bell() -> tuple[array[qubit, 1], array[qubit, 1]]:
    a, b = qubit(), qubit()
    h(a); cx(a, b)
    return array(a), array(b)

@guppy
def impl_bell() -> tuple[LogicalBlock[7], LogicalBlock[7]]:
    a, b = sp.prep_zero_non_ft(), sp.prep_zero_non_ft()
    sp.h(a); sp.cx(a, b)
    return a, b

valid_stabilizer_state_preparation(spec_bell, impl_bell, sp.CODE_DEF)   # True
```

A physical \|0000000> is **not** a valid Steane \|0>_L (it violates the X
stabilizers), so it returns `False`.

## `n_impl_ancillas`

This is the **peak** number of physical ancilla qubits the implementation holds at once,
beyond the n (or 2n) data qubits. Leaving it at `None` means 0. Too small →
`SelenePanicError: Panic (#1001): No more qubits available to allocate.` An
over-estimate is harmless (14 also returns `True` for the QEC example). Reference
values:

| Gadget | Peak ancillas |
|---|---|
| `reichardt_qec_cycle(q)` | 3 |
| `steane_x_qec_cycle` then `steane_z_qec_cycle`, each with a fresh `prep_zero_non_ft()` | 7 (each cycle frees its block) |
| `knill_qec_cycle(q, a0, a1)` | 14 |

## Steane primitives (`code.steane.primitives`)

`guppyft.code.steane.primitives` (alias `sp`) holds the physical gadgets that the
Steane architecture is built from. They operate on `guppyft.std.LogicalBlock[7]`, a
struct with field `data_qs: array[qubit, 7]` and a `.discard()` method. Use them
in verification impls or in your own logical-level gadgets.

| Primitive | Signature |
|---|---|
| `CODE_DEF` | Steane `StabilizerCode` |
| `prep_zero_non_ft()` | `-> LogicalBlock[7]` (non-FT encoder; fine for verification) |
| `prep_zero_ft()` | `-> PreBlock[7, 1]` (flagged; call `.force_check()` → `Option[LogicalBlock[7]]`) |
| `prep_t_state_ft()` | `-> PreBlock[7, 8]` (non-Clifford: uses `ry`, **cannot** be verified) |
| `inject_t / inject_tdg(blk, t_state @owned)` | magic-state injection (non-Clifford overall) |
| `reichardt_qec_cycle(q)` | dense flag-based syndrome extraction + LUT correction using 3 physical ancillas |
| `steane_x_qec_cycle / steane_z_qec_cycle(q, a @owned)` | Steane-style syndrome extraction + correction with ancilla \|0>_L |
| `knill_qec_cycle(q, a0 @owned, a1 @owned)` | Knill (teleportation) QEC |
| `x y z h s sdg (blk)`, `cx cz (b0, b1)` | transversal logical Cliffords (S = physical Sdg, and vice versa) |
| `measure_z(blk @owned) -> RawMeasurement[7]`, `decode(m @owned) -> bool` | logical Z measurement |

`PreBlock[N, F]` (in `guppyft.std.state_factory`) holds a candidate block plus
**unread** flag measurements. Deferring `.read()` lets several preparations run in
parallel. `StateFactory[N, F, MAX_BATCH].new(prep_routine, max_attempts)` batches
`PreBlock`s (with optional dynamic batch caps via `.get_state_with_batch_size_limit`)
and retries up to `max_attempts`. Both are the building blocks for new architectures; see
[architecture_development.md](architecture_development.md).
