# Algorithmic state preparation

| Import module under `guppyalgos.algorithms.state_preparation` | API |
|---|---|
| package itself | `multiplexor_prep(state)` → `(qs) -> None`; normalized nonempty 1D complex amplitudes, zero padding to next power of two, little-endian amplitude indices. Caller initializes all `ceil(log2(len(state)))` qubits to zero. Returned function supports `with dagger`. |
| `diagonal` | `diagonal_unitary_walsh(diagonal, truncation_threshold=1e-10)` → `(qs) -> None`; power-of-two vector of unit-modulus complex entries. Input is diagonal **entries**, not phase angles. Synthesizes up to global phase; threshold 0 retains every non-global term. |
| `diagonal` | `fast_walsh_hadamard_transform(phases)` → unnormalized real coefficients; `FWHT(FWHT(v)) == len(v)*v`. Power-of-two length. |
| `alias_sampling` | `alias_samp_prep(prob_dist, precision, uniform_state_prep_box=uniform_state, compare_box=comparator_ripple_cuccaro, fanout_op=fanout_basic)` → `(index, alternative, keep, comparison, comparison_result, dagger: bool) -> None`. |
| `alias_sampling` | `AliasSamplingRegs[n_index_q,n_keep_q]` fields `index`, `alternative`, `keep`, `comparison`, `comparison_result`. Two index-width arrays, two keep-width arrays and one qubit. |
| `alias_sampling` | `discard_alias_sampling_garbage(index @owned, alternative @owned, keep @owned, comparison @owned, comparison_result @owned)` → retained index. Use after UNPREPARE has cleared workspace, not immediately after PREPARE. |
| `alias_sampling.alias_table` | `Aliaser(probs, n_precision_bits)`; `.draw(n)`, `.get_indices_with_no_alternative()`, `.probability_dist_from_table()`, `len(table)`. `.probs` stores keep probabilities after construction, not the original distribution; `.aliases` stores alternative indices. |
| `alias_sampling.alias_table` | `discretize_distribution(dist, n_bits)` rounds normalized probability mass to multiples of `2**(-n_bits)`, preserving total mass. Validate nonnegative finite normalized input first. |
| `alias_sampling.alias_prep` | `qrom_bitstrings_from_alias_table(alias_table, precision)` returns tuples `(alternative_bits, keep_bits)`; `build_alias_fanout(alias_bitstrings, fanout_op=fanout_basic)` → `(control, AltAndKeep) -> None`. |
| `alias_sampling.alias_prep` | `AltAndKeep[n_alt,n_keep]` is the heterogeneous tuple alias; `UniformWithDagger` is a Python typing protocol requiring `__call__(n_amps, *, dagger=False)`. |

Alias preparation loads **probabilities**, multiplexor preparation loads **amplitudes**.
For LCU choose `sqrt(abs(coefficients)/alpha)` with multiplexor, or
`abs(coefficients)/alpha` with alias sampling. Preserve signs in SELECT.
Alias widths: `n_index=ceil(log2(len(prob_dist)))`,
`n_keep=ceil(log2(1/precision))`; use `0 < precision < 1`. Current underlying unary
QROM requires at least three probabilities. Alias PREPARE entangles index with
workspace. Retain every register, perform SELECT, call the same factory result
with final argument `True`, then retain all workspace and include it in the preparation-state reflection. Inserting SELECT generally leaves alias workspace entangled even after UNPREPARE; only discard it when zero restoration is established (for example an immediate PREPARE/UNPREPARE round trip).
`AliasSamplingRegs` packages resources but does not allocate them or automatically
invoke this six-argument function.

Do not treat a Walsh circuit's omitted global phase as harmless after controlling
it: that becomes a relative phase and must be explicitly restored. State preparation
is specified on zero input, so testing a preparation state and inverse is more useful
than treating an arbitrary completion as a unique unitary.

Runnable examples: `algorithms_preparation.py` compares complex amplitudes up to
global phase, checks inverse preparation and a Walsh action; `algorithms_alias.py`
checks forward/inverse restoration and classical table reconstruction.
