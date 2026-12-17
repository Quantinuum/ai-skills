# API coverage and lookup

The source-derived [JSON inventory](api_inventory.json) records **316 public
top-level definitions** (including classes), their public methods/fields, and
**233 explicit export entries** at the `v0.2.0` revision in [setup](setup.md). Export
entries may alias definitions; these counts are not distinct algorithm counts.
This conservative boundary includes deep-module helpers as well as advertised
package exports. Empty namespace modules are not executable features.

Inventory class members record `kind`, `signature`, and `decorators`, distinguishing
properties (attribute access), setters, class methods, static methods, and ordinary
methods. Installed-package inventories leave `revision` null unless the supplied
directory is itself the Git worktree root; use installation provenance for those.

Use this page to find a family, then read the relevant guide. Use the JSON only
for exact leaf signatures, field order, source locations, or upgrade auditing.
Examples demonstrate selected contracts; documentation coverage does not mean
every implementation or input size has been simulated.

| Source prefix under `guppyalgos` | Coverage and examples |
|---|---|
| `primitives.arithmetic` | [API](primitives_arithmetic_api.md); [composition](primitives_composition.md); `primitives_arithmetic.py` |
| `primitives.gate_decompositions` | [API](primitives_gate_decompositions_api.md); `primitives_logic.py` |
| `primitives.state_preparation` | [API](primitives_state_preparation_api.md); `primitives_state_preparation.py`, `primitives_fourier.py` |
| `primitives.pauli` | [API](primitives_pauli_api.md); `primitives_pauli_and_statistics.py` |
| `primitives.rotations` | [API](primitives_rotations_api.md); `primitives_rotations.py` |
| `primitives.subroutines` | [API](primitives_subroutines_api.md); `primitives_logic.py`, `primitives_fourier.py` |
| `primitives.measurement` | [API](primitives_measurement_api.md); `primitives_pauli_and_statistics.py`, `primitives_fourier.py` |
| `algorithms.select` | [SELECT/QROM](algorithms_select.md); `algorithms_select.py` |
| `algorithms.state_preparation` | [PREPARE](algorithms_preparation.md); `algorithms_preparation.py`, `algorithms_alias.py` |
| `algorithms.phase_estimation` | [estimation/evolution](algorithms_estimation_evolution.md); `algorithms_estimation.py` |
| `algorithms.amplitude_amplification` | Same estimation reference: supplied helper coverage and unavailable higher-level estimators are distinguished explicitly |
| `algorithms.time_evolution` | Same estimation/evolution reference; `algorithms_trotter.py` |
| `algorithms.block_encoding` | [LCU/qubitization/QSVT/THC](block_encoding.md); `block_*.py` |
| `testing` | [Testing helpers](testing.md): statevectors, projected operators, phase and endianness; [example](../examples/testing_helpers.py) |
| `utils.guppy`, `utils.python` | [utility API](primitives_utilities_api.md); composition and numerical verification across examples |
| `errors.import_errors.NumbaImportError` | Exception for optional Numba-dependent functionality; use NumPy phase compilation when Numba is absent, or install the optional dependency for a specifically requested Numba path |

`utils.__all__` also explicitly exports `_unsafe_array_borrow` and
`_unsafe_array_unborrow`; their underscore names indicate implementation-oriented
operations even though they are exported. Prefer normal ownership and the safe
array utilities; inspect paired low-level usage before adapting library internals.

Additional re-exports: `primitives.arithmetic.compute_and` and `uncompute_and`
alias `temp_and_compute` and `temp_and_uncompute`; their cleanup contracts are
identical. `algorithms.phase_estimation.canonical_phase_estimation` is the
module containing `qpe`/`iqpe`, not an additional callable algorithm.
`primitives.measurement.__all__` lists **`iqft_dynamic` without defining it** in
this snapshot. Use `iqft_and_measure`; avoid wildcard imports from this package.
Similarly, `primitives.rotations.__all__` lists `basis_rotation_implementation`
without defining it there. Its actual import is
`from guppyalgos.primitives.state_preparation import basis_rotation_implementation`.

## Coverage boundaries

Complete symbol documentation and representative executable examples have
different validation scopes. Read the [example index](examples.md) and fresh run evidence before
claiming a path is verified. In particular:

- Optional acceleration and chemistry integrations are not base dependencies.
- Grover/amplitude-amplification namespaces may be empty; do not invent a
  `grover()` or complete amplitude estimator because a directory has that name.
- A method present in a protocol can be unimplemented by a particular concrete
  class; the register-incremented rotation inverse methods are examples.
- Width-zero/one, invalid addresses, arbitrary inverse implementations, and
  nonfinite inputs need their own evidence. The library does not validate every
  mathematical precondition at every layer.

To inspect one symbol without loading the entire inventory:

```sh
python - <<'PY'
import json
from pathlib import Path
api = json.loads(Path('references/api_inventory.json').read_text())
for item in api['definitions']:
    if 'QROM' in item['symbol']:
        print(item)
PY
```
