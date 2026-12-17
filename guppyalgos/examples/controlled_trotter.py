"""Controlled multi-step Strang evolution, including an identity energy offset."""

import numpy as np
from scipy.linalg import expm
import zixy.qubit.pauli as zqp
from guppylang import guppy
from guppylang.std.quantum import h, cx, discard_array
from guppylang.std.debug import state_output
from guppyalgos.algorithms.time_evolution.trotter import cntrl_trotter_higher_order
from guppyalgos.utils import qarray
from guppyalgos.utils.guppy.array import join_arrays
from selene_sim import Quest

HAMILTONIAN = zqp.RealTermSum.from_str('(0.6, Z0), (0.2, X0), (0.1, I0)')
STEP = cntrl_trotter_higher_order(HAMILTONIAN, 1, 2)
TIME, N_STEPS = 0.4, 4
DT = 2 * TIME / (np.pi * N_STEPS)


@guppy
def main() -> None:
    control, state, reference = qarray(1), qarray(1), qarray(1)
    h(control[0])
    h(reference[0])
    cx(reference[0], state[0])
    for _ in range(N_STEPS):
        STEP(control[0], state, DT)
    combined = join_arrays(control, state, 2)
    all_qubits = join_arrays(combined, reference, 3)
    state_output('state', all_qubits)
    discard_array(all_qubits)


if __name__ == '__main__':
    main.check()
    main.compile()
    shot = main.emulator(n_qubits=3).with_seed(7).run().results[0]
    traced = Quest.extract_states_dict(shot.entries)['state']
    axes = [traced.total_qubits - 1 - q for q in reversed(traced.specified_qubits)]
    actual = traced.state.reshape([2]*3).transpose(axes).reshape(-1)
    # Logical order control, state, reference, with control least significant.
    off = actual[0::2].reshape(2, 2).T * 2
    on = actual[1::2].reshape(2, 2).T * 2
    identity, z, x = np.eye(2), np.diag([1, -1]), np.array([[0, 1], [1, 0]])
    delta = TIME / N_STEPS
    step = (expm(-1j*.6*z*delta/2) @ expm(-1j*.2*x*delta)
            @ expm(-1j*.6*z*delta/2) * np.exp(-1j*.1*delta))
    expected = np.linalg.matrix_power(step, N_STEPS)
    # Fix only one common phase, derived from the inactive branch.
    phase = np.trace(off) / abs(np.trace(off))
    off, on = off / phase, on / phase
    np.testing.assert_allclose(off, identity, atol=1e-8, rtol=0)
    np.testing.assert_allclose(on, expected, atol=1e-8, rtol=0)
    exact = expm(-1j * (.6*z + .2*x + .1*identity) * TIME)
    error = float(np.linalg.norm(on - exact, ord=2))
    assert error < 1e-4, error
    print(f"Both control branches match; product error={np.max(abs(on-expected)):.3g}; exact-evolution operator error={error:.3g}")
