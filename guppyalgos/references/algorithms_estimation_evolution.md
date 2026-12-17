# Estimation and Hamiltonian evolution

## Phase estimation

Imports: `from guppyalgos.algorithms.phase_estimation import qpe, iqpe,
hadamard_test, QubitizationRegs, qubitized_power_oracle`.

- `qpe(phase_reg, unitary_regs, power_oracle)` borrows both registers. **Caller must
  Hadamard-prepare the phase register** and prepare a system eigenstate (or known
  superposition). Oracle signature `(control: qubit, regs: Regs, power: int) -> None`
  must actually apply controlled `U**power`. QPE calls powers `2**i`, then IQFT.
- `iqpe(phase_reg, unitary_regs, inverse_power_oracle)` is **inverse QPE, not
  iterative phase estimation**. It applies QFT then inverse powers. Supply the
  inverse oracle; the function does not infer or invert a forward oracle.
- `hadamard_test(ancilla, unitary_regs, controlled_unitary)` includes both Hadamards.
  Start ancilla in zero, supply `(control, regs) -> None`, then measure it yourself.
  `1-2*P(1) = Re(<psi|U|psi>)`. Imaginary part needs a deliberate phase-shifted
  protocol, not a fabricated `imaginary=True` option.
- `QubitizationRegs[n_prep_q,TargetRegs]` owns `prep` and `target` fields.
  `qubitized_power_oracle(control, regs, power, controlled_walk)` repeats a walk
  with signature `(control, prep_array, target_array) -> None`. Wrap its fourth
  argument in a named Guppy function to satisfy the three-argument QPE callback.

Phase signs depend on the **actual oracle**. The library's `binary_fraction(bits)`
decodes its QPE readout to `phi in [0,2)`, with eigenvalue `exp(i*pi*phi)`.
For Trotter `U=exp(-i*pi*time*H/2)`, use
`phase_to_energy_qpe(phi, total_time, phase_wraps)` from `guppyalgos.utils`:
`E=-2*(phi+2*phase_wraps)/total_time`, with `total_time` in the library's
rotation-time units. For physical time `t`, `total_time=2*t/pi`.
`phase_to_energy_qubitized_qpe(phi, normalization)` uses
`E=-normalization*cos(pi*phi)` for this library's walk reflection sign.
An energy interval or known wrapping branch is required to resolve phase aliasing.
Verify an exactly representable eigenphase before decoding molecular energies.

## Amplitude estimation support

`from guppyalgos.algorithms.amplitude_amplification.qae import
prepare_and_measure_once, prepare_and_measure`:

- `prepare_and_measure_once(state_prep)` allocates an `n`-qubit work array plus a
  target; callback `(register, target) -> None`; returns measured `bool` and
  discards work.
- `prepare_and_measure(state_prep, repeat: nat)` returns the frequency of target 1.
  Require `repeat >= 1`; this estimates probability `a`, not amplitude `sqrt(a)`.
  Standard error approximately `sqrt(a*(1-a)/repeat)`; no quadratic speedup.
- `amplitude_amplification.grover` currently contains no implementation. There is
  no exported general Grover or iterative/QFT amplitude-estimation driver to call.
  Compose reflections/oracles yourself only when requested and label that code.

## Trotter and Suzuki product formulas

All imports below are from `guppyalgos.algorithms.time_evolution.trotter`.
Hamiltonian input is `zixy.qubit.pauli.RealTermSum`; qubit count is explicit
(use largest occupied index plus one, not number of occupied labels for sparse labels).

| Factory/helper | Signature/returned operation |
|---|---|
| `trotter_first_order` | `(hamiltonian, n_state_qubits=None, cx_ladder=CXLadderLog, rz_method=rz)` → `(state, time_step: float) -> None` |
| `cntrl_trotter_first_order` | `(hamiltonian, n_state_qubits=None, cx_ladder=CXLadderLog, controlled_rz_method=crz, rz_method=rz)` → `(control, state, time_step) -> None` |
| `trotter_higher_order` | `(hamiltonian, n_state_qubits, order, cx_ladder=CXLadderLog, rz_method=rz)` → `(state, time_step) -> None` |
| `cntrl_trotter_higher_order` | same plus `controlled_rz_method=crz` before `rz_method` → controlled step |
| `trotter_from_sequence` | `(ham_terms, sequence, n_state_qubits, cx_ladder=CXLadderLog, rz_method=rz)` → step |
| `cntrl_trotter_from_sequence` | same plus `controlled_rz_method=crz` before `rz_method` → controlled step |
| `ham_sim_trotter` | `(trotter_step, n_steps, time_step, n_state_qubits)` → `(state) -> None` |
| `suzuki_sequence` | `(n_terms, order)` → `list[(term_index, time_factor)]`; even order >=2 |
| `scale_sequence` | `(sequence, factor)` scales dimensionless time factors |

The actual gate convention is `exp(-i*pi*H*time_step/2)`: runtime `time_step`
is in Guppy half-turn rotation units, NOT physical time directly. To simulate
`exp(-i*H*t)` set `time_step=2*t/(pi*n_steps)`. Total physical time is
`n_steps*pi*time_step/2` (`hbar=1`). Sequence weights multiply runtime time once, not twice.
Higher even Suzuki orders include negative steps. First/higher order uncontrolled
factories omit identity terms; controlled factories retain their relative phases.
The sequence factories use supplied term indices directly: align schedule indices
with the supplied term list and validate nonnegative step counts before construction.

For QPE, controlled evolution is required; repeating an uncontrolled simulation in
a control block is not a substitute unless all operations support that modifier.
Compare finite-step dynamics with dense `expm(-1j*H*t)` for a small system and check
convergence as step size decreases; inverse cancellation alone does not establish
correct sign, term ordering or error scaling. See `algorithms_trotter.py`.
For an identity offset and several controlled time steps, use
[controlled_trotter.py](../examples/controlled_trotter.py): it verifies both
control branches with one shared phase and reports an operator-norm error
against the exact physical-time exponential.
