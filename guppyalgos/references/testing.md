# Numerical testing with upstream helpers

This module ships in the released **guppyalgos 0.2.0** wheel (`quantinuum-nexus~=26.2.0`;
it was absent from the legacy `0.1.0` wheel). Import helpers from `guppyalgos.testing`.
See [the runnable example](../examples/testing_helpers.py) for tested contracts.

## Choose the quantity and preserve phase

- `get_statevector(main, n_qubits, *, main_args_dict=None)` runs a program with a
  `state_output("result_state", ...)` snapshot (`from guppylang.std.debug import state_output`;
  subsystem helpers pair with `from selene_sim import Quest` and
  `Quest.extract_states_dict(shot.entries)`). Keyword `main_args_dict` supplies
  runtime inputs. It returns `states["result_state"].state` directly: the full
  `2**n_qubits` QuEST snapshot in **little-endian physical qubit order** (physical
  qubit `q` has index weight `2**q`, so with physical qubits `[0, 1]` initialized
  to zero, applying `X` to qubit `0` puts the nonzero amplitude at index `1`, not
  `2`), including workspace and ignoring `specified_qubits` order. Unlike
  `get_unitary` below, it has no `endianness` option; `SeleneQuestState.get_single_state()`
  and `get_global_state()` instead permute by `specified_qubits` with
  `specified_qubits[0]` as MSB.
- `get_unitary(circ, n_qubits, endianness=Endianness.BIG, n_extra_qubits=0, *, simulator=None)`
  reconstructs a matrix for a borrowed state-register circuit and corrects
  basis-preparation phases (optionally overriding the Selene `simulator` plugin).
  `endianness` defaults to `Endianness.BIG` (putting `circ` qubit `0` in the MSB,
  so `X` on `qs[0]` of `[0, 1]` maps column `0` to row `2`; pass `Endianness.LITTLE`
  for little-endian register order at row `1`). Hidden ancillas must be zero on exit.
  Compare a whole matrix with one shared global phase, never fit a separate phase
  per column.
- `assert_unitary_modifiers(circ, n_qubits, *, expected_unitary, endianness=Endianness.BIG, n_extra_qubits=0, threshold=1e-8)`
  (`0.2.0+`) verifies `circ`, its `with dagger:` inverse, and its `with control(...):`
  variants against `expected_unitary` up to global phase.
- `get_unitary_assumed_phase` has the same argument shape but uses a reduced-state
  extraction that loses phase information. It cannot establish relative column
  phase or coherent controlled behavior. Do not substitute it for `get_unitary`
  to make a failing phase-sensitive comparison pass.
- `get_unitary_projected(circ, n_state_qubits, post_select_dict,
  pre_select_dict=None, endianness=Endianness.BIG, n_extra_qubits=0)` returns an
  **unnormalized** projected matrix. Use this for an LCU block versus `H/alpha`.
  The circuit borrows one to three projected registers followed by the state
  register. Dictionary insertion order defines the projected argument order;
  boolean-list lengths define widths. Inputs default to zero. Explicit preselection
  must have exactly matching names and widths. The helper wraps the circuit with
  its own snapshots and cleanup; the supplied circuit must return its borrowed
  registers intact. Keep its internal workspace separate from named projections.
- `assert_cntrl_unitary(circ, expected_active_unitary, n_state_qubits,
  post_select_dict, control_name="control", ...)` expects a first control register
  conjugated by Hadamards inside `circ`. It compares the control projections with
  `(I+A)/2` and `(I-A)/2` using a common phase across both. A raw controlled-A
  circuit without those Hadamards does not satisfy this helper's contract.

For a projected state rather than an operator, use
`get_statevector_projected(main, n_qubits, post_select_dict, renormalize=True,
*, main_args_dict=None)`. Projection names refer to `state_output` tags and are
processed in dictionary order, with each boolean list ordered like its tagged
register. The returned `.state` vector uses little-endian physical order over the
remaining unprojected qubits. Set **`renormalize=False`** to retain postselection
probability in the squared norm. `statevector_projected_selene` exposes the full
state container and the `returned_state_tag` option when physical-register
metadata is needed. Do not identify a normalized conditional state with `H/alpha`.

`RunnableGuppy` is the module's type alias for a Guppy function definition,
compiled HUGR `Package`, or `EmulatorInstance`; it is not an additional runner.
`get_statevector` and projected-state helpers accept these forms. Matrix helpers
accept a circuit function. All use local statevector emulation and need a qubit
budget including workspace; none is a hardware execution interface.

## Phase, order, and inspection utilities

| Helper | Contract and appropriate use |
|---|---|
| `Endianness` | `BIG` or `LITTLE` for unitary/matrix helpers (default `BIG`); raw `.state` returns from `get_statevector` and `get_statevector_projected` are always little-endian physical order, and register bit lists are little endian. Choose explicitly. |
| `switch_endianness`, `switch_matrix_endianness` | Bit-reverse a vector or both matrix axes; do not merely transpose the operator. |
| `align_phase` | Makes the first significant array element real; requires a nonzero element above its threshold. |
| `assert_allclose_ignorephase` | Aligns one phase for each whole array, retaining internal relative phases. For an all-zero expected block, use NumPy directly: phase alignment is undefined. |
| `project_state_onto_bitstring` | Project a `SeleneQuestState` onto named physical qubits, controlling renormalization and which qubits remain specified. |
| `get_total_state_on_only_specified_registers` | Requires simultaneous snapshots of a pure subsystem unentangled with omitted qubits; check workspace separately before discarding information. |
| `SubQuestState` | Subsystem wrapper with density-matrix, branch-distribution, and single-state/Dirac inspection (`get_single_state()` orders `specified_qubits[0]` as MSB and always unit-normalizes; read unnormalized little-endian postselection weight from `selene_state.state`). Single-state extraction must not replace a mixed-state analysis. |
| `extract_state_branches_in_superposition` | Enumerate projected branches with register-order metadata; distinguish branch probabilities from normalized states. |
| `hamming_weight` | Count set bits within a width; used in basis-preparation phase correction. |
| `chebyshev_power_matrix` | Classical Chebyshev matrix reference for a projected walk; independently check your walk's sign and normalization. |

The [API inventory](api_inventory.json) records exact signatures, defaults,
methods and fields for all 19 public definitions in this module. Search by symbol
rather than loading the full inventory. Selected helpers have executable coverage;
this reference is not a claim that every inspection path is runtime-validated.

[Upstream source](https://github.com/Quantinuum/guppyalgos/blob/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064/guppyalgos/testing/__init__.py).
