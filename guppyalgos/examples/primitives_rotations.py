"""Compare register and phase-gradient Y rotation against an analytic state."""
import numpy as np
from selene_sim import Quest
from guppylang import guppy
from guppylang.std.debug import state_output
from guppylang.std.quantum import qubit, x, discard, discard_array
from guppyalgos.utils import qarray
from guppyalgos.primitives.rotations import RotationRegisterIncremented, RotationPhaseGradient, RotationAxisY
from guppyalgos.primitives.state_preparation.phase_gradient import phase_gradient, Convention

prepare_gradient = phase_gradient(3, Convention.Standard)

@guppy
def main() -> None:
    word = qarray(3)
    x(word[0])
    x(word[2])  # integer 5 => theta=2*5/8=1.25 half-turns
    direct = qubit()
    direct_rotation = RotationRegisterIncremented[3, RotationAxisY](RotationAxisY())
    direct_rotation.compose(word, direct)
    state_output("direct", direct)
    gradient = qarray(3)
    prepare_gradient(gradient)
    kickback = RotationPhaseGradient(gradient, RotationAxisY())
    target = qubit()
    kickback.compose(word, target)
    state_output("kickback", target)
    kickback.daggered(word, target)
    state_output("restored", target)
    discard_array(kickback.phase_gradient)  # resource is owned by the struct
    discard_array(word)
    discard(direct)
    discard(target)

if __name__ == "__main__":
    main.check()
    main.compile()
    shot = main.emulator(n_qubits=12).with_seed(7).run().results[0]
    states = Quest.extract_states_dict(shot.entries)
    theta = 1.25
    expected = np.array([np.cos(np.pi*theta/2), np.sin(np.pi*theta/2)])
    for label in ("direct", "kickback"):
        actual = states[label].get_single_state()
        assert np.isclose(abs(np.vdot(expected, actual)), 1.0)
    assert np.isclose(abs(states["restored"].get_single_state()[0]), 1.0)
    print("Register rotation, phase kickback, and resource inverse passed")
