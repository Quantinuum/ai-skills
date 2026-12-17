# LCU, qubitization, QSVT and THC

Targets the public `guppyalgos` API at commit `4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`.
Use `qubitization` (US spelling), `LCUCntrl`, and `SelectTHCCntrl`; similarly
named interfaces in other checkouts are not interchangeable. Read the companion
`guppylang` skill for borrowing, static arrays and modifier rules.

## Signed Pauli LCU

`LCUData.from_hamiltonian(...)` is a class method; `data.amplitudes` is a
property, not a callable. Likewise use `term.is_one_body` as an attribute.

For H = sum_j c_j P_j use alpha = sum_j |c_j|, PREPARE amplitudes
sqrt(|c_j|/alpha), and SELECT branches exp(i arg(c_j)) P_j. Putting coefficient
signs in PREPARE loses them when PREPARE† is applied. Preserve an explicit
identity term or separately report the energy offset. Registers use little-endian
indices; map sparse/nonconsecutive physical qubit labels to 0..n-1 before factories.
Reject empty/all-zero Hamiltonians and nonfinite coefficients before preprocessing.
For a single term, use its signed Pauli directly: the multi-term helpers assume
at least two terms. Never let `ceil(log2(1))=0` accidentally select a two-term helper.

`LCU` applies PREPARE, SELECT, UNPREPARE in that order. PREPARE's inverse is
not a guarantee that the address becomes zero: in general it remains entangled.
Only its zero-projected block is H/alpha; success probability on psi is
||H psi||²/alpha². Do not normalize the projected amplitudes when validating.

`examples/block_h2_lcu.py` is the main composition template. Its five signed
terms have H2's common two-qubit form, but coefficients are explicitly illustrative.
For physical H2 ask for geometry, basis, fermion mapping, tapering sector, and
identity/nuclear energy conventions, or accept a supplied qubit Hamiltonian with
that provenance. Do not invent a chemistry calculation. The example checks every
matrix column coherently through an entangled reference, not only probabilities
or a forward/inverse roundtrip. A single common global phase is allowed; separate
column phase alignment would conceal incorrect relative signs.
The validator reports both the removed common phase and the raw discrepancy.
Before embedding an oracle into a phase-sensitive controlled construction,
verify that phase relative to the inactive branch; never align branches separately.

| Public API (`guppyalgos.algorithms.block_encoding.lcu`) | Composition contract |
|---|---|
| `LCU(prepare, select, unprepare).compose(prep, target)` | Oracles borrow matching generic PrepRegs/TargetRegs; only UNPREPARE=PREPARE† yields the usual symmetric encoding. |
| `LCUCntrl(prepare, cntrl_select, unprepare).compose(control, prep, target)` | Controlled SELECT has extra leading ControlRegs; prepare/unprepare are unconditional. Control-off identity requires true inverses. |
| `LCUData.from_hamiltonian(ham)` | zixy RealTermSum/ComplexTermSum to n_state_qubits, n_terms, n_prep_qubits, pauli_strings, coeffs, coefficient_phases, l1_norm. Phases are arg(c)/pi. |
| `LCUData.amplitudes` | sqrt(abs(coeffs)/l1_norm), length n_terms. `multiplexor_prep` pads with zeros to power of two; SELECT only enumerates actual terms. |
| `build_single_cntrl_select(data)` | Exactly 2 terms, one preparation qubit; no external control. |
| `build_double_cntrl_select(data)` | 3 or 4 terms, two preparation qubits; no external control. |
| `build_unary_iteration_select(data, comp_and_op=toffoli, uncomp_and_op=toffoli)` | General multi-term SELECT, two-term fallback. Budget n_prep-1 temporary qubits for normal unary implementation. Custom compute/uncompute must agree coherently. |
| `build_cntrl_single_cntrl_select(data)` | Two terms; returned `(control: qubit, prep: array[qubit,1], state)->None`. |
| `build_cntrl_unary_iteration_select(data, comp_and_op=..., uncomp_and_op=...)` | General externally controlled SELECT; two-term fallback. Distinguish external control from address bits. |

Leaf-module helpers in `lcu.lcu_helpers` include
`select_with_cntrl_paulis(pauli_strings_le, coefficient_phases, n_state_qubits, n_terms)`
(two terms), `get_doubly_cntrl_paulis(pauli_string, size, phase=0.0)` and
`select_with_doubly_cntrl_paulis(...)` (two address bits). Prefer the validated
`build_*` wrappers. See the generated API inventory for exact leaf signatures.

## Walk and polynomial composition

| Public API | Contract |
|---|---|
| `qubitization.Qubitization(block_encoding, reflection)` | LCU with array PREPARE, generic target; `compose(prep,target)` applies W=RL. Reflection is `Reflection(cnx_method)` with n_controls=n_prep-1. |
| `Qubitization.power(prep,target,power)` | Positive compile-time nat; zero rejected. |
| `qubitization.QubitizationCntrl(cntrl_block_encoding, controlled_reflection)` | `LCUCntrl` with a single external control and `ReflectionCntrl(cnx_method)` with n_prep controls. `compose(control,prep,target)` and `power(control,prep,target,power)` preserve control-off identity. |
| `qsvt.QSVT(lcu,lcu_dagger,phases).compose(signal,prep,target)` | Alternates L and L†, one query then one phase per entry, with signal Hadamards at endpoints. phases is frozenarray[float,n_phases]. Project signal AND PREPARE. |

Actual reflection is R=I-2|0><0|. Thus zero-projected W^k equals
(-1)^k T_k(H/alpha), assuming the Hermitian involutory signed-Pauli LCU construction.
The uncontrolled walk's docstring omits this sign. A global sign of an uncontrolled
walk becomes a measurable relative sign in controlled QPE; do not silently erase it.
`examples/block_walk_qsvt.py` checks W² against T2 and a zero-phase one-query QSVT
against H/alpha. This deliberately simple QSVT example verifies composition,
not phase synthesis or an arbitrary polynomial implementation.

For non-Hermitian input construct SELECT† by conjugating coefficient phases;
LCU(prepare,select_dagger,unprepare) then represents L†. Do not reuse L unless
it is self-adjoint. Preserve term order and identical magnitude preparation.
QSVT phases use reflection convention in half-turns; use
`guppyalgos.utils.qsp_phase_reflection` when converting supported radians-based
QSP phases, and independently verify polynomial parity, scale, interval, and
approximation error. A list length is not a sufficient polynomial degree proof.

`QSPAngleFinder.phi` **already performs** `qsp_phase_reflection`; pass it directly
to QSVT rather than converting twice. [polynomial_synthesis.py](../examples/polynomial_synthesis.py)
checks a fitted nonzero phase sequence against the independently expected
projected block H/(2 alpha). Its Fourier/GQSP example uses contiguous symmetric
Laurent support; the current factorization's internal indexing assumes this
shape, despite FourierPolynomial accepting more general supports.

## THC data and quantum boundary

THC is not a turnkey molecule-to-circuit API. Classical factorization and rotation
synthesis remain caller choices. `examples/block_thc_preprocessing.py` verifies
synthetic weights and QROM layouts. `generate_thc_parameters` does not compute
chemistry integrals. Source notebooks provide fuller resource-state composition;
do not claim that preprocessing alone implements the THC Hamiltonian.

All following names are exported by `guppyalgos.algorithms.block_encoding.thc`:

| API | Data/contract |
|---|---|
| `THCParameters(one_body_coefficients,two_body_coefficients,one_body_rotations,two_body_rotations)` | n-mode t vector, rank×rank symmetric zeta, angle shapes (n,n-1) and (rank,n-1). Givens angles use full-turn fractions. |
| `validate_thc_parameters(parameters)` | Returns (n_modes,thc_rank); checks dimensions/n>=2/nonempty rank, not coefficient symmetry/finiteness. Check those separately for external data. |
| `generate_thc_parameters(n_orbitals,thc_rank,seed=7)` | Synthetic deterministic example arrays, never molecular provenance. |
| `THCPreparedTerm(mu,nu,coefficient)`, `.is_one_body` | nu=None means one-body. |
| `build_thc_alias_terms(parameters)` | Upper-triangle two-body terms: diagonal zeta/4, off-diagonal zeta; one-body coefficients -t. Alpha is sum abs of THESE prepared weights. |
| `build_select_data(terms,n_index_qubits,one_body_sentinel)` | LE flattened [mu bits, nu bits, one_body, sign]; sentinel rank represents one-body nu. |
| `encode_givens_rotations(rotations,precision_bits,n_indices)` | [row][neighbor][angle bit] table; checks capacity but does not pad rows. |
| `encode_combined_givens_rotations(two_body_rotations,one_body_rotations,precision_bits,n_index_qubits)` | Address [mu...,c], c most significant; one-body block starts at 2**n_index_qubits, gap padded by zero angles. |
| `build_thc_lcu_data(parameters,rotation_precision_bits=...,alias_precision_bits=...)` | Classical normalization and QROM factories. Positive precision required, all-zero weights rejected. |
| `THCData` | alias_probabilities, alias_precision, select_data_loader, qrom_1_and_2_body, qrom_2_body; n_alias_qubits, n_index_qubits, n_keep_qubits, n_modes, n_givens, rotation_precision_bits. No allocated resource states or ready LCU. |
| `SelectTHCCntrlRegs(one_body_flag,coefficient_sign,first_index_qreg,second_index_qreg)` | Named prepared quantum fields, index arrays width n_index_q. |
| `THCWalkTargetRegs(spin_up,spin_down)` | Each borrowed orbital array has width n_modes. |
| `load_select_registers(select_data_loader,alias_index,select_regs)` | XOR-loads prepared fields; apply same loader/address again to clear before undoing PREPARE. |
| `SelectTHCCntrl(combined_qrom_compute,two_body_qrom_compute,cascade,equality_cnx).compose(control,prep_register,target_registers)` | Select with generic Rotator cascade. combined address width n_index+1; angle data array[array[qubit,precision],n_modes-1]. equality_cnx takes n_index controls. |

To compose a complete THC block, build alias PREPARE and its genuine inverse;
load select fields into a structured PREPARE register; give SelectTHCCntrl the
matching QROMs and Givens cascade; recover any owned cascade resource; unload
fields and undo alias preparation. Choose resource-backed or resource-free
rotation implementation explicitly. Angle data are parallel registers, not one
reused serial register. Account for alias work, sign/index fields, spin registers,
rotation data, five SELECT work qubits, QROM/equality temporaries, and any phase
gradient resource. Validate a small projected dense operator before scaling.

`examples/block_thc_select.py` checks and compiles a nontrivial decoded two-body
SELECT with actual phase-gradient preparation and explicit final resource ownership.
It is a Guppy/HUGR composition check, not a dense THC operator validation.
On the current main API, specialize the loader as
`load_select_registers[n_alias_q, n_index_q, n_select_data]`, where
`n_select_data = 2*n_index_q + 2`. The extra width parameter replaces the old
annotation that failed on the published 0.1.0 release. The separate
[loader example](../examples/block_thc_loader.py) checks coherent loading and
unloading of the fields; it does not establish a complete THC block encoding.
Do not present the full alias-PREPARE/loader/SELECT pipeline as runtime-validated.

The walk example additionally verifies controlled LCU's off block is I and on
block is H/alpha, plus an interferometric controlled-walk block (I-H/alpha)/2.
Its QSVT check explicitly includes signal in the projected register. The cnx
implementation uses measurement-based AND uncompute: a discarded physical
workspace bit can be 1. The verifier permits this only when explicitly selected,
requires a single occupied workspace basis row (no residual entanglement), and
keeps amplitudes unnormalized. This tests one seeded trajectory; broad testing
across all measurement branches remains distinct from this example's evidence.
