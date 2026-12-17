# Primitive and utility API inventory

Source snapshot: `Quantinuum/guppyalgos@4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. These inventories cover every non-underscore top-level function/class defined under `guppyalgos.primitives` and `guppyalgos.utils`, public methods/properties, and struct/dataclass fields. Imported third-party symbols and unexported private helpers are excluded. Explicitly exported underscore borrow helpers and assigned callable/type aliases are documented at the end of their family catalogs. Canonical defining-module imports work even when a name is not re-exported.

Read [composition guidance](primitives_composition.md) first, then only the family needed. The signatures and short contracts below are source-derived, not a claim that every variant has been executed. Full upstream docstrings can contain stale examples; use current signatures and the corrections in the composition guide.

| Family | Reference |
|---|---|
| arithmetic | [primitives_arithmetic_api.md](primitives_arithmetic_api.md) |
| gate_decompositions | [primitives_gate_decompositions_api.md](primitives_gate_decompositions_api.md) |
| measurement | [primitives_measurement_api.md](primitives_measurement_api.md) |
| pauli | [primitives_pauli_api.md](primitives_pauli_api.md) |
| rotations | [primitives_rotations_api.md](primitives_rotations_api.md) |
| state_preparation | [primitives_state_preparation_api.md](primitives_state_preparation_api.md) |
| subroutines | [primitives_subroutines_api.md](primitives_subroutines_api.md) |
| utilities | [primitives_utilities_api.md](primitives_utilities_api.md) |
