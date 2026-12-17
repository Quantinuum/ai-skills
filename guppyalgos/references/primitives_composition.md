# Composing primitives correctly

Use the companion `guppylang` skill for the language. This guide covers the library's additional contracts at public release `0.2.0`, commit `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`. Read only the linked API family needed for a task; the [complete inventory](primitives_api.md) is a lookup tool, not required context for every request.

The exhaustive catalogs are large. Search their symbol headings, then read the
matching section instead of loading the whole family. For example:
`rg -n '^### .*adder_ripple_gidney_mod' references/primitives_arithmetic_api.md`.

## Select a family

| User needs | First choice | Next reference / runnable example |
|---|---|---|
| Add/subtract, compare, multiply, exponentiate a register | Cuccaro/Gidney ripple arithmetic | [arithmetic API](primitives_arithmetic_api.md), [arithmetic example](../examples/primitives_arithmetic.py) |
| Increment/decrement or count occupied bits | Linear-depth/CCA incrementers; Hamming-weight factories | arithmetic API and arithmetic example |
| Multi-control operation or clean logical AND | Exact `cnx`; paired temporary AND | [gate API](primitives_gate_decompositions_api.md), [logic example](../examples/primitives_logic.py) |
| GHZ, equal superposition over L indices, fixed particle number | `ghz_state`, `uniform_state(L)`, `dicke_nk` | [state API](primitives_state_preparation_api.md), [state example](../examples/primitives_state_preparation.py) |
| Fermionic real orbital rotation | `basis_rotation_implementation` | state API; validate square real orthogonal input |
| Apply or exponentiate a Pauli term | `pauli_to_gate`, `pauli_exp`, `cntrl_pauli_exp` | [Pauli API](primitives_pauli_api.md), [Pauli example](../examples/primitives_pauli_and_statistics.py) |
| Rotation controlled by an encoded angle | Register-incremented or phase-gradient rotator | [rotation API](primitives_rotations_api.md), [rotation example](../examples/primitives_rotations.py) |
| Indexed rotation, Givens sequence | `QROMRotations`, `GivensCascadePhaseGradient` | rotation API; provide matching QROM compute/uncompute |
| QFT for further coherent processing | `qft`, `iqft` | [subroutines API](primitives_subroutines_api.md), [Fourier example](../examples/primitives_fourier.py) |
| Final Fourier readout | `qft_and_measure`, `iqft_and_measure` | [measurement API](primitives_measurement_api.md), Fourier example |
| Equality/parity, reflections, fanout, swaps, teleportation | Dedicated subroutine | subroutines API, logic example |
| Pauli expectation with error bars | Measurement factories + binary/observable estimators | measurement API, Pauli example |
| Bit conversion, array ownership, custom transversal gates, QSP phase fitting | Python / Guppy utilities | [utilities API](primitives_utilities_api.md) |

## Python construction versus Guppy execution

Python factories consume classical configuration (Pauli strings, matrix data, dimensions, synthesis accuracy) and return Guppy functions. Construct those outside `@guppy main`, then call the resulting function inside. Examples: `pauli_exp(P, n)`, `uniform_state(L)`, `phase_gradient(n)`, `hamming_weight_func(n)`, `cnx_approx(n, epsilon)`, comparator and rotation synthesis factories.

Guppy structs are constructed inside Guppy when they hold qubits, callbacks, or axis objects. Fields define constructor order; inspect the catalog's fields rather than inventing a `.build()` method. `RotationRegisterIncremented[3, RotationAxisY](RotationAxisY())` needs an explicit register size because it owns no register from which to infer the size. Phase-gradient rotations can infer that size from their resource array. Protocols such as `Ladder`, `Rotator`, `RotationAxis` describe method requirements; instantiate a concrete implementation.

Borrowed arrays are mutated in place and must eventually be measured, returned, or discarded by the owner. A `@owned` argument transfers ownership. A returned quantum register is not ordinary classical data. Never use Python closures, arbitrary Python lists, or runtime slicing as a substitute for library factories and static array shapes.

## Arithmetic contracts and edge cases

Arithmetic arrays are little endian: `qs[0]` has weight 1. Adders generally preserve `a` and overwrite `b` with `(a+b) mod 2**n`; `_mod_dagger` subtracts `a`. Carry-out variants accept a separate clean output; their inverses expect the carry correlated with the previous computation. A standalone subtractor carrying a borrow is a different operation from uncomputing an already computed carry. Controlled variants take an additional first control and use the public release prefix `cntrl_`; use the catalog for the full name. Use explicit library inverse/controlled variants: measurement-assisted bodies are not automatically legal inside Guppy `dagger`/`control` blocks.

Read each multiplier/exponentiator signature: distinguish accumulation into a separate register from in-place multiplication by a classical constant. In-place multiplication modulo `2**n` is reversible only for odd multipliers; upstream validates its admissible constants. Exponentiation uses its stated odd-base and width constraints. Incrementers have `_1`, `_2`, general, controlled, and decrement variants; CCA variants have clean/conditionally clean ancilla contracts and sizing helpers. Do not assume these suffixes are interchangeable algorithms on the same width.

`comparator_ripple_cuccaro(a,b,target)` toggles the target for `a<b`; the partial comparator's Args text contains the opposite inequality, so use the complete function's contract. Partial compute/inverse halves require the same clean ancilla and restore intermediate modified inputs only after the inverse half. `comparator_vandaele(n)` is a distinct factory; consult its returned signature.

At this snapshot the uncontrolled Gidney modular implementation accesses `anc[0]` after allocating `n-1` ancillas before its `n==1` branch. The Cuccaro comparator has independent `if n==1` and `if n==2 ... else` branches, so width 1 falls into the general path too. Treat these as source-observed edge risks; use `n>=2` or explicitly validate a width-1 alternative (CX for modular addition) rather than claiming these cases are supported. Empty widths require their own source/check evidence.

`hamming_weight_func(n)` takes elements out of the borrowed source and returns `(count,junk)`. For reversible use, call the matching `hamming_weight_func_inv(n)` with the original array and both returns to restore it. For terminal use, call `source.discard_all_taken()`, then measure/discard both outputs. Do not discard the emptied array as if it still contained qubits.

## Phases, Paulis, and rotations

`angle(t)` denotes `pi*t` radians. `pauli_exp(P,n)(qs,angle(t))` implements `exp(-i*pi*t*P/2)`. Thus a physical `exp(-i*c*time*P)` needs `t=2*c*time/pi`. `pauli_exp` and the depth-1 variant reject all-identity Paulis; the controlled factory has an identity branch implementing a control-only phase. Identity contributions can be global for uncontrolled evolution but affect controlled evolution and QPE; preserve them deliberately.

Use `zixy.qubit.pauli.String`, with indexed terms such as `String.from_str("X0 Y2")`, not unverified Qiskit string ordering. Factories validate indices against the register. `pauli_to_z_basis(..., dagger=True)` restores the basis. Current ladder class names are `CXLadderLinear` and `CXLadderLog`; older examples may say `LinearCXLadder`. Depth-1 Pauli exponentiation exchanges resources and feedforward for quantum depth; it is not simply an alias for the ladder implementation.

Both `RotationRegisterIncremented` and `RotationPhaseGradient` interpret a d-bit integer x as a **positive half-turn parameter `2*x/2**d`**. For the latter prepare `phase_gradient(d, Convention.Standard)` and transfer it into the struct; this resource is preserved and reusable but still must be consumed afterward, for example `discard_array(rotator.phase_gradient)`. `Convention.Reciprocal` reorders the phase schedule and is not the arithmetic kickback convention.

Axis objects implement `prepare_basis`/`restore_basis`; X/Y/Z are supported. Givens variants take a pair of qubits (consult the exact signature) and rotate within the corresponding excitation sector. `givens_with_custom_rz` and `basis_rotation_implementation` allow substituting the elementary rotation implementation.

**Unavailable inverses:** `RotationRegisterIncremented.daggered` and `GivensRotationRegisterIncremented.daggered` raise `NotImplementedError` in this release. Forward `.compose` works; do not promise their inverse or pass them into a higher-level path that calls it. `RotationPhaseGradient.daggered` is implemented. `QROMRotations.daggered` invokes its configured uncompute, rotator inverse, then compute; ensure the chosen load/unload contract actually supports that ordering (usual XOR QROM is involutory). Merely satisfying a method name does not make an unavailable inverse executable.

Comparator-based Rz factories expose approximation accuracy and ancilla-count helpers. `repeat_until_success_rz` takes a resource-state preparation callback; `dummy_theta_resource_state` is an ideal rotation-based resource constructor, not a fault-tolerant distillation or synthesis solution. Report resource assumptions when using it. Hamming-weight phasing amortizes a shared rotation over a register; preserve its weight/junk uncomputation.

## Logical subroutines and cleanup

`temp_and_compute` needs a clean |0> target; `temp_and_t_state_compute` needs a |T> target. Use the matching `temp_and_uncompute`, then **discard its target**: it uses projection and feedforward and does not promise a clean |0> result. Index variants expose their own temporary-register contracts. Relative-phase `ccx/ccz` implementations are not drop-in exact controlled gates; the `_dg` and phase-correction partners must match the intended larger construction.

Exact CNX options include default, single ancilla, Toffoli ladder, CCA clean/dirty and teleportation implementations. `cnx_approx(n,epsilon)` is randomized and requires an RNG; its approximation contract is not exact equality. Use it only with an explicit error budget and simulator checks appropriate to approximation, not in an exact oracle by accident.

Ladders expose ascending/descending and their daggers. For Toffoli ladders inspect `n_gates`, `num_ancilla`, `log_toffoli_ladder_num_ancilla`, and the odd-register-length requirement. `cnx_ladder_logdepth` and `ccx_v_chain_logdepth` are Python factories with distinct register layouts. Use their sizing helpers instead of guessing scratch registers.

Fanout copies computational-basis information through entanglement, not arbitrary quantum states. Basic/logarithmic and measurement-assisted implementations have different ancilla needs; pair measurement compute/uncompute and use `*_total_qubits` helpers. Parity toggles its target; the LAQCC variant internally uses feedforward and falls back to sequential for small widths. Equality restores both registers and toggles a flag. Reflections implement `I-2|0><0|`, so their sign differs from `2|0><0|-I`; this sign matters when controlled or used in a walk. Use `ReflectionCntrl` for the explicit external-control contract.

SwapUp has qubit/register overloads and requires valid indexing into at least two states; helpers check compatible widths. Teleportation transfers the source state using measurement and correction; follow the exact ownership signature when consuming the sender and receiver. Prefer library `split_array`, `join_arrays`, and nested variants for moving owned arrays. The explicitly exported `_unsafe_array_borrow` / `_unsafe_array_unborrow` helpers are advanced low-level interfaces: always restore the exact emptied source on every path; see the utility catalog. Prefer normal borrowing or owned split/join.

## Readout, classical analysis, and validation

`qft`/`iqft` preserve a coherent register and include bit reversal. Dynamic `qft_and_measure`/`iqft_and_measure` return little-endian booleans after projecting borrowed qubits; discard or reset the register afterward. They cannot replace a QFT whose quantum output is subsequently used coherently.

Direct Pauli measurement factories consume their `@owned` registers; Hadamard-test measurement borrows the system. Inspect output labels in the implementation before collecting samples. Binary statistics use `False -> +1`, `True -> -1`; variance is the plug-in variance of the sample mean `(1-mean**2)/N`, standard error its square root. Zero empirical variance at an all-equal sample is not a rigorous zero-width confidence interval. Observable estimators combine coefficients and term statistics under their independence assumptions; retain term labels and shot counts.

Integer and fixed-point bits are little endian. `binary_fraction(bits)` is a QPE-style number in `[0,2)`, using one integer bit, **not** the usual `[0,1)` convention. `phase_to_energy_qpe` assumes `U(t)=exp(-i*pi*t*H/2)` and implements `-2*(phase+2*wraps)/t`; `phase_to_energy_qubitized_qpe` uses `-normalization*cos(pi*phase)`. Match the unitary definition before converting. Trotter/analysis helpers use explicit little-endian matrix conventions and can return pandas tables; do not confuse a dominant approximate Trotter eigenphase with an exact Hamiltonian energy.

QSP utilities expose Chebyshev and Fourier polynomials, QSP/GQSP angle finders and compiler choices. Read their normalization, parity, and degree constraints and optimizer residual properties. They are Python preprocessing; a fitted phase list still needs verification of the implemented polynomial and downstream phase convention. Optional Numba support is a separate dependency.

For each composed program: call `.check()`, `.compile()`, and run a small semantic oracle. Basis-state truth tables test arithmetic but do not detect relative phases; add coherent round trips or statevector overlaps. Treat zero-ancilla, boundary widths, control-off/on, adjoints, identity terms and ordering as separate cases. The examples check representative compositions, not every catalog symbol or decomposition variant. Use upstream per-family tests when selecting a variant not exercised here.

Selene `as_dict()` can return scalar boolean outputs as integers 0/1, so compare by value (`== 1`) rather than Python object identity (`is True`).
