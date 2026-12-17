# Logical-level programs (Steane and C4-Helix)

Applies to guppyft 0.7.2 (`quantinuum-nexus~=26.2.0`). Example: [05_logical_program.py](../examples/05_logical_program.py).

At the logical level you write Guppy directly against a code's logical operations,
not against `guppylang.std.quantum`. This lets you hand-place QEC cycles, choose
when magic states are prepared, and so on. The compiled HUGR then uses the
architecture's logical HUGR extension (such as `guppyft.steane.ops`). An architecture
instance lowers it to physical operations with `implement_ops`.

```
logical Guppy  ──compile()──▶  logical HUGR  ──SteaneInstance.implement_ops()──▶  physical HUGR  ──▶ Selene / Nexus
```

## Steane logical API: `guppyft.code.steane.logical`

```python
import guppyft.code.steane.logical as sl
```

| Item | Signature / meaning |
|---|---|
| `sl.Qubit()` | Allocate a logical \|0>_L. The type is **linear** (not copyable or droppable), so it must be consumed by `measure_z` or `free`. |
| `sl.measure_z(q @owned) -> sl.Measurement` | Transversal Z measurement. Call `.decode() -> bool` on the result. `Measurement` is copyable. |
| `sl.free(q @owned)` | Release the block. |
| `sl.x y z h s sdg (q)` | Transversal single-qubit Cliffords. |
| `sl.cx cz (q0, q1)` | Transversal two-qubit Cliffords. |
| `sl.qec_cycle(q)` | One QEC cycle of the instance's configured style (`+0` blocks / `+2` qubits for `Reichardt`, `+1` block / `+7` qubits for `Steane`, `+2` blocks / `+14` qubits for `Knill`). |
| `sl.prep_t_state() -> sl.Qubit` | Fault-tolerant T\|+>_L (occupies a block until injected). |
| `sl.inject_t(q, magic @owned)`, `sl.inject_tdg(...)` | Magic-state injection; consumes `magic`. |
| `sl.t(q)`, `sl.tdg(q)` | Convenience: `prep_t_state` + `inject_t`/`inject_tdg`. |
| `sl.rz(q, angle)`, `sl.swap(q0, q1)` | **Declared but not implemented** in 0.7.2. `implement_ops` fails with `RuntimeError ... guppyft.steane.ops.rz ... remains`. |

Most single-qubit ops also exist as methods: `q.h()`, `q.t()`, `q.qec_cycle()` and
`q.measure_z()`. Two-qubit ops are module functions only.

```python
@guppy
def custom_t(q: sl.Qubit) -> None:
    magic = sl.prep_t_state()
    sl.qec_cycle(magic)        # clean the magic state before use
    sl.qec_cycle(q)
    sl.inject_t(q, magic)

@guppy
def main() -> None:
    q = sl.Qubit()
    sl.h(q)
    for _ in range(4):         # T^4 = Z
        custom_t(q)
    sl.h(q)
    output("result", sl.measure_z(q).decode())   # always 1

# 1 data + 1 magic + 1 Steane QEC ancilla block = n_blocks=3 (or n_blocks=2 with Reichardt)
steane = SteaneBuilder.new(n_blocks=3).build()
physical = steane.implement_ops(main.compile())
EmulatorBuilder().build(physical, n_qubits=22).statevector_sim().with_shots(3).run()
```

Notes:

- `guppylang.std.quantum.qubit` and `sl.Qubit` are different types, so you cannot pass
  one to the other's gates, but they may coexist in one program. With
  `steane.encode(pkg)` both become Steane blocks. With `steane.implement_ops(pkg)` the
  computational `qubit()`s stay **raw, unencoded physical qubits**: a program with one
  of each needs 15 qubits under `encode` but only 9 under `implement_ops`. Use
  `implement_ops` only on purely logical programs unless you want that.
- Automatic QEC insertion (`QECPolicy`) and factory configuration
  (`RUSStateFactoryConf`) **still apply** to logical programs. The instance decides
  how each logical op is implemented, so one logical program can be lowered by several
  instances and compared (example 05 compares 2q-depth for default vs Knill +
  factory(2)).
- `steane.encode(pkg)` also works on a purely logical program, because the
  computational-to-logical step leaves logical ops unchanged. `implement_ops` is the
  precise call and skips tket `Normalize()`.
- Size `n_blocks` and `n_qubits` as in [steane_encoding.md](steane_encoding.md#choosing-n_blocks):
  in guppyft 0.7+, `n_blocks` includes QEC ancilla blocks (`+0` Reichardt, `+1` Steane,
  `+2` Knill). One data qubit + Steane `qec_cycle` needs `n_blocks=2` and 15 qubits;
  example 05's T gadget needs `n_blocks=3` and 22 qubits; logical teleport needs
  `n_blocks=3` / 22 qubits (default) or `n_blocks=5` / 36 qubits (Knill + factory(2)).
- Programs with `prep_t_state`/`t` need `.statevector_sim()`, not Stim.
- For hand-written physical gadgets that operate on `LogicalBlock[7]` (one level
  lower), use `guppyft.code.steane.primitives`. See
  [verification.md](verification.md#steane-primitives-codesteaneprimitives).

## C4-Helix logical API: `guppyft.code.helix.logical`

`guppyft.code.helix.logical` (new in guppyft 0.7+) exposes a 2-logical-qubit-per-block
co-design API (`Block`, `TState`, `LogicalMeasurement[2]`). Each `Block` holds logical
qubits `0` and `1`:

```python
import guppyft.code.helix.logical as hl

@guppy
def helix_block_ops() -> None:
    blk = hl.prep_zero()                 # |00>_L (or hl.Block(), or hl.prep_plus() for |++>_L)
    hl.x(blk, 0)                         # targeted 1q Pauli/T with runtime index 0 or 1 -> |10>_L
    hl.cx(blk)                           # intra-block CX (0 -> 1) -> |11>_L; also cz, swap, ss
    hl.h_all(blk)                        # H on both logical qubits -> |-->_L
    hl.qec_cycle(blk)
    m0, m1 = hl.measure_x_all(blk).decode()   # LogicalMeasurement[2].decode() -> array[bool, 2]
    output("m0", m0)
    output("m1", m1)

logical_pkg = helix_block_ops.compile()  # emits guppyft.helix.ops / guppyft.helix.types
```

Key Helix operations:
- Allocation & teardown: `hl.prep_zero() -> hl.Block`, `hl.prep_plus() -> hl.Block`, `hl.free(blk)`, `hl.prep_t_state() -> hl.TState`, `hl.free_t_state(t_state)`.
- Block-wide ops: `hl.h_all(blk)`, `hl.ss(blk)`, `hl.cx(blk)` (0 → 1), `hl.cz(blk)`, `hl.swap(blk)`, `hl.qec_cycle(blk)`.
- Indexed single-qubit ops (`i: int` in `{0, 1}`): `hl.x(blk, i)`, `hl.y(blk, i)`, `hl.z(blk, i)`, `hl.t(blk, i)`, `hl.tdg(blk, i)`, `hl.inject_t(blk, i, t_state)`, `hl.inject_tdg(blk, i, t_state)`.
- Inter-block ops: `hl.cx_between_blocks(ctrl, tgt, i, j)` and `hl.cx_transversal(ctrl, tgt)`.
- Destructive measurement: `hl.measure_z_all(blk)` / `hl.measure_x_all(blk)` → `LogicalMeasurement[2]` (`.decode() -> array[bool, 2]`).
- Public `guppyft 0.7.2` ships the logical HUGR bindings (`guppyft.code.helix.logical`) for co-design and Nexus Console workflows; there is no local `guppyft.code.helix.encode` physical lowering module in the client wheel.
