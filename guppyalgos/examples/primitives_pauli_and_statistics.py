"""Pauli exponential's analytic state and finite-shot expectation conventions."""
import numpy as np
import zixy.qubit.pauli as zqp
from selene_sim import Quest
from guppylang import guppy
from guppylang.std.angles import angle
from guppylang.std.debug import state_output
from guppylang.std.quantum import discard_array
from guppyalgos.utils import qarray
from guppyalgos.primitives.pauli.pauli_exp.pauli_exp import pauli_exp
from guppyalgos.primitives.measurement.stats import estimate_expectation_from_binary_samples
from guppyalgos.utils.python.binary import int_to_bits, bits_to_int, float_to_fixed_point, fixed_point_to_float
from guppyalgos.utils.python.phase import binary_fraction, phase_to_energy_qpe, phase_to_energy_qubitized_qpe

exp_xx = pauli_exp(zqp.String.from_str("X0 X1"), 2)

@guppy
def main() -> None:
    qs = qarray(2)
    exp_xx(qs, angle(0.5))  # exp(-i pi XX/4)
    state_output("xx", qs)
    discard_array(qs)

if __name__ == "__main__":
    main.check()
    main.compile()
    shot = main.emulator(n_qubits=6).with_seed(7).run().results[0]
    actual = Quest.extract_states_dict(shot.entries)["xx"].get_single_state()
    expected = np.array([1,0,0,-1j])/np.sqrt(2)
    assert np.isclose(abs(np.vdot(expected, actual)), 1)
    stats = estimate_expectation_from_binary_samples({False:75, True:25})
    assert stats.expectation == 0.5
    assert np.isclose(stats.variance, 0.0075)
    assert np.isclose(stats.standard_error, np.sqrt(0.0075))
    assert bits_to_int(int_to_bits(-3, 4, signed=True), signed=True) == -3
    assert fixed_point_to_float(float_to_fixed_point(1.375, 3, int_bits=1), int_bits=1) == 1.375
    assert binary_fraction([True, False, True]) == 1.25
    assert phase_to_energy_qpe(0.5, 2.0) == -0.5
    assert np.isclose(phase_to_energy_qubitized_qpe(1.0, 2.0), 2.0)
    print("Pauli amplitudes, shot variance, bit order, and phase units passed")
