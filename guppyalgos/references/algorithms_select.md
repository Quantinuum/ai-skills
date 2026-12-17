# SELECT and data lookup

All addresses are little endian: register position 0 has weight 1. Python factories
return Guppy functions; construct these outside `@guppy`, then call inside it.
Default unary iteration allocates work qubits and uses measurement based AND
uncomputation; do not assume `with dagger` or `with control` supports these factories.
Use their explicit controlled/inverse variants. Current unary iteration accesses
`work_qreg[0]`: use at least two address qubits (factory tables at least three rows).
Empty, singleton and two-row tables need a separately implemented small selector.

For L rows not a power of two, prepare support only on indices 0..L-1.
For equal weights use `multiplexor_prep(np.ones(L)/np.sqrt(L))`, which pads
unused amplitudes with zeros, or `uniform_state(L)` with its width contracts.
Hadamards on all address qubits populate invalid rows. See
[coherent_qrom.py](../examples/coherent_qrom.py) for a five-row forward-state and
coherent-unload check, including bit order and hidden workspace.

| Import module under `guppyalgos.algorithms` | API and contract |
|---|---|
| `select` | `build_select_unary_from_data(data_input, data_to_ctrl_op, comp_and_op=temp_and_compute, uncomp_and_op=temp_and_uncompute)` → `(index, targets) -> None`. The host factory maps each row to `(control, targets) -> None`; generic target may be a struct. |
| `select` | `build_cntrl_select_unary_from_data(...)` → `(control, index, targets) -> None`; external control 0 is identity. |
| `select` | `select_unary_iteration(controlled_ops, comp_and_op, uncomp_and_op, index_qreg, state_qreg)` directly accepts a static array of controlled functions. Valid index `i` applies only op `i`; unused address branches perform no selected op. |
| `select.select_unary_iteration` | `cntrl_select_unary_iteration(controlled_ops, comp_and_op, uncomp_and_op, control, index_qreg, state_qreg)` is the explicit controlled low-level variant. |
| `select.pauli_select` | `pauli_select_unary_iteration(pauli_strings, n_state_qubits, comp_and_op=..., uncomp_and_op=...)` → `(index, state) -> None`; input `zixy.qubit.pauli.Strings`, not a Hamiltonian with coefficients. |
| `select.qrom` | `qrom_unary_iteration(data_input, fanout_op=fanout_basic, comp_and_op=..., uncomp_and_op=..., fanout_from_data_fn=fanout_from_data)` → `(index, targets) -> None`. XORs row into target, so applying twice clears previously loaded data. All-False initial target is needed to read the row directly. |
| `select.qrom.controlled_qrom_unary_iteration` | `cntrl_qrom_unary_iteration(...)` → `(control, index, targets) -> None`; same factory options. Not re-exported from `select.qrom`. |
| `select.qrom` | `qrom_measure_uncompute(data_input, comp_and_op=..., uncomp_and_op=...)` → `(index, target @owned) -> None`. Consumes loaded target by X measurements with phase correction; index is retained. Only flat Boolean rows. Never use/re-discard target afterwards. |
| `select.selectswap` | `selectswap(data_inputs, n_target_registers, fanout_op=..., comp_and_op=..., uncomp_and_op=..., fanout_from_data_fn=..., uncompute=False)` → `(index_i, index_j, target_registers) -> None`. Row address `i`, column `j` puts entry `i*n_target_registers+j` in target register 0. |
| `select.accumulator` | `accumulator_unary_iteration(controlled_ops, comp_and_op, uncomp_and_op, index_qreg, state_qreg)` applies ops `0,...,l-1` for address `l`; require `l < len(ops)` on every populated branch. |
| `select.accumulator` | `guarded_accumulator_unary_iteration(...)` is identity for out-of-range addresses. Same signature. |
| `select` | `SelectRotator(qrom_rotations, pauli_action)` struct; `.compose(index_regs, data_qregs, control_regs, rotation_regs)` applies rotation, central Pauli, inverse rotation through `QROMRotations.compose/daggered`. Central callable takes `(control_regs, rotation_regs)`; disjoint controls and loaded-data/rotation/index resources are mandatory. See rotations reference. |

Default QROM rows may be `list[bool]` or equal-width nested lists mapped onto
nested arrays. Supply `fanout_from_data_fn(data, fanout_op)` for heterogeneous
registers (alias sampling supplies `build_alias_fanout`). Keep quantum resource
ownership in register structs, not captured Python closures or rotator instances.

SelectSWAP requires at least two target registers **and at least three QROM rows**.
Rows have equal nonzero Boolean width; final row is zero padded. Address widths are
`ceil(log2(ceil(len(data)/n_target_registers)))` and
`ceil(log2(n_target_registers))`. For a non-power-of-two column count, ensure no
amplitude on invalid columns. Forward loads all row registers then SwapUps; it
leaves additional data in workspace. Inverse `uncompute=True` reverses SwapUp
then XOR clears data. Discarding additional loaded registers is not coherent cleanup.

## Lower-level cascade API

All names below live in `select.select_unary_iteration`. They are decomposition
building blocks; prefer complete SELECT/QROM routines unless implementing a new walk.
`get_index_bools(n_index_qubits, n_index_elements, index_fn)` is a Python helper;
pass `guppyalgos.utils.int_to_bits`. `msb_diff_depths(bools)` returns cascade depths,
not physical qubit indices: 0 means the most significant qubit.

- `compute_cascade(comp_and_op, max_cascade_depth, msb_diff_depth, bools, index_qreg, work_qreg)`.
- `adjacent_and(msb_diff_depth, index_qreg, work_qreg, bools)`.
- `uncompute_cascade(next_msb_diff_depth, current_cascade_depth, bools, index_qreg, work_qreg, uncomp_and_op)`.
- `compute_cntrl_cascade(comp_and_op, max_cascade_depth, msb_diff_depth, bools, control_q, index_qreg, work_qreg)`.
- `cntrl_adjacent_and(msb_diff_depth, control_q, work_qreg)`.
- `uncompute_cntrl_cascade(next_msb_diff_depth, current_cascade_depth, bools, control_q, index_qreg, work_qreg, uncomp_and_op)`.

Compute runs from high index to index 0 and uncompute reverses it. Work width is
`n_index-1` uncontrolled, `n_index` controlled. AND helpers take two controls then
clean target; arbitrary replacement operations must preserve the compute/uncompute
contract. These helpers assume consistent cascade state; calling them independently
without establishing the invariant is not a supported shortcut.

Runnable composition: `examples/algorithms_select.py` exercises QROM, controlled
QROM, measurement uncompute, SelectSWAP and both accumulator variants.
