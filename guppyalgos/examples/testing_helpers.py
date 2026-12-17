"""Upstream testing helpers: relative phase, projected normalization, bad inputs."""
import numpy as np
from guppylang import guppy
from guppylang.std.builtins import array
from guppylang.std.quantum import qubit, h, x, cz, rz, discard, discard_array
from guppylang.std.angles import angle
from guppylang.std.debug import state_output
from selene_sim import Quest
from guppyalgos.testing import (Endianness, assert_unitary_modifiers, get_statevector, get_unitary,
    get_unitary_projected, get_statevector_projected, assert_cntrl_unitary, switch_matrix_endianness)
from guppyalgos.utils import qarray

@guppy(unitary=True)
def phase(q: array[qubit, 1]) -> None:
    rz(q[0], angle(0.5))

@guppy
def flip_q0_state() -> None:
    qs = qarray(2)
    x(qs[0])
    state_output('result_state', qs)
    discard_array(qs)

@guppy
def flip_q0(qs: array[qubit, 2]) -> None:
    x(qs[0])

@guppy
def interferometer(control: array[qubit, 1], target: array[qubit, 1]) -> None:
    h(control[0])
    cz(control[0], target[0])
    h(control[0])

@guppy
def projected_state() -> None:
    q = qubit()
    h(q)
    state_output('selection', q)
    discard(q)

if __name__ == '__main__':
    phase.check()
    flip_q0_state.check()
    flip_q0.check()
    interferometer.check()
    projected_state.check()
    assert np.flatnonzero(np.abs(get_statevector(flip_q0_state, 2)) > 1e-8).tolist() == [1]
    shot = flip_q0_state.emulator(n_qubits=2).run().results[0]
    assert np.flatnonzero(np.abs(Quest.extract_states_dict(shot.entries)['result_state'].get_single_state()) > 1e-8).tolist() == [2]
    assert np.flatnonzero(np.abs(get_unitary(flip_q0, 2)[:, 0]) > 1e-8).tolist() == [2]
    assert np.flatnonzero(np.abs(get_unitary(flip_q0, 2, endianness=Endianness.LITTLE)[:, 0]) > 1e-8).tolist() == [1]
    expected = np.diag(np.exp([-1j*np.pi/4, 1j*np.pi/4]))
    actual = get_unitary(phase, 1, endianness=Endianness.LITTLE)
    common_phase = np.vdot(expected, actual)
    np.testing.assert_allclose(actual/(common_phase/abs(common_phase)), expected, atol=1e-8, rtol=0)
    assert_unitary_modifiers(phase, 1, expected_unitary=expected, endianness=Endianness.LITTLE)
    block = get_unitary_projected(interferometer, 1, {'control':[False]}, endianness=Endianness.LITTLE)
    np.testing.assert_allclose(np.abs(block), np.diag([1, 0]), atol=1e-8, rtol=0)
    assert_cntrl_unitary(interferometer, np.diag([1, -1]), 1, {})
    raw = get_statevector_projected(projected_state, 1, {'selection':[False]}, renormalize=False)
    np.testing.assert_allclose(np.linalg.norm(raw)**2, 0.5, atol=1e-8)
    normalized = get_statevector_projected(projected_state, 1, {'selection':[False]}, renormalize=True)
    np.testing.assert_allclose(np.linalg.norm(normalized), 1, atol=1e-8)
    for bad in ({'other':[False]}, {'control':[False, False]}):
        try:
            get_unitary_projected(interferometer, 1, {'control':[False]}, pre_select_dict=bad)
        except ValueError:
            pass
        else:
            raise AssertionError('Mismatched preselection must fail')
    marker = np.diag([0, 1, 2, 3])
    np.testing.assert_array_equal(switch_matrix_endianness(marker), np.diag([0, 2, 1, 3]))
    print('Testing helpers: relative phase, coherent control, projection norm, endianness and invalid keys/widths passed')
