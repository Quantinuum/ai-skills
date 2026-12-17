"""Complex state loading, inverse cleanup and a Walsh diagonal phase operation."""
import numpy as np
from guppylang import guppy
from guppylang.std.builtins import dagger
from guppylang.std.debug import state_output
from guppylang.std.quantum import discard_array
from selene_sim import Quest
from guppyalgos.algorithms.state_preparation import multiplexor_prep
from guppyalgos.algorithms.state_preparation.diagonal import diagonal_unitary_walsh, fast_walsh_hadamard_transform
from guppyalgos.utils import qarray

STATE = np.array([1, 2j, -1, 0], dtype=complex) / np.sqrt(6)
DIAGONAL = np.exp(1j * np.array([0.0, 0.2, -0.3, 0.7]))
prep = multiplexor_prep(STATE)
phase = diagonal_unitary_walsh(DIAGONAL, truncation_threshold=0.0)

@guppy
def main() -> None:
    qs = qarray(2)
    prep(qs)
    state_output("prepared", qs)
    with dagger:
        prep(qs)
    state_output("clean", qs)
    prep(qs)
    phase(qs)
    state_output("phased", qs)
    discard_array(qs)

def little_state(record):
    # Quest state-output arrays put the first emitted qubit in the MSB position.
    state = record.get_single_state()
    return state.reshape((2, 2)).T.reshape(-1)

def same_state(actual, expected):
    assert np.isclose(abs(np.vdot(expected, actual)), 1.0, atol=1e-7)

if __name__ == "__main__":
    main.check()
    main.compile()
    result = main.emulator(n_qubits=2).with_seed(7).run()
    states = Quest.extract_states_dict(result.results[0].entries)
    same_state(little_state(states["prepared"]), STATE)
    same_state(little_state(states["clean"]), np.array([1, 0, 0, 0]))
    same_state(little_state(states["phased"]), DIAGONAL * STATE)
    vector = np.array([0.1, 0.3, -0.2, 0.8])
    assert np.allclose(fast_walsh_hadamard_transform(fast_walsh_hadamard_transform(vector)), 4 * vector)
    print("PASS: complex PREPARE, inverse, Walsh phase, FWHT involution")
