"""GHZ, non-power-of-two uniform, and Dicke state semantic checks."""
import numpy as np
from selene_sim import Quest
from guppylang import guppy
from guppylang.std.debug import state_output
from guppylang.std.quantum import discard_array
from guppyalgos.utils import qarray
from guppyalgos.primitives.state_preparation.ghz import ghz_state
from guppyalgos.primitives.state_preparation.uniform import uniform_state
from guppyalgos.primitives.state_preparation.dicke_state import dicke_nk

prepare_uniform = uniform_state(3)

@guppy
def main() -> None:
    a = qarray(3)
    ghz_state(a)
    state_output("ghz", a)
    discard_array(a)
    b = qarray(2)
    prepare_uniform(b)
    state_output("uniform", b)
    discard_array(b)
    c = qarray(3)
    dicke_nk(c, 1)
    state_output("dicke", c)
    discard_array(c)

if __name__ == "__main__":
    main.check()
    main.compile()
    shot = main.emulator(n_qubits=12).with_seed(7).run().results[0]
    states = Quest.extract_states_dict(shot.entries)
    ghz = states["ghz"].get_single_state()
    expected = np.zeros(8); expected[[0,7]] = 1/np.sqrt(2)
    assert np.isclose(abs(np.vdot(expected, ghz)), 1)
    # Selene array state output orders the first qubit as the most significant axis.
    uniform = states["uniform"].get_single_state().reshape(2,2).T.flatten()
    assert np.isclose(abs(np.vdot(np.array([1,1,1,0])/np.sqrt(3), uniform)), 1)
    dicke = states["dicke"].get_single_state()
    expected = np.zeros(8); expected[[1,2,4]] = 1/np.sqrt(3)
    assert np.isclose(abs(np.vdot(expected, dicke)), 1)
    print("GHZ, uniform support, and Dicke state amplitudes passed")
