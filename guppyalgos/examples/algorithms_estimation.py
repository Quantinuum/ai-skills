"""QPE caller preparation, inverse QPE, Hadamard test and sampling baseline."""
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import qubit, h, z, cz, x, measure, measure_array, collect_measurements, discard
from guppyalgos.algorithms.phase_estimation import qpe, iqpe, hadamard_test
from guppyalgos.algorithms.amplitude_amplification.qae import prepare_and_measure_once, prepare_and_measure
from guppyalgos.utils import qarray, binary_fraction

@guppy
def z_power(control: qubit, target: qubit, exponent: int) -> None:
    for _ in range(exponent):
        cz(control, target)

@guppy
def z_control(control: qubit, target: qubit) -> None:
    cz(control, target)

@guppy
def good(register: array[qubit, 1], target: qubit) -> None:
    x(target)

@guppy
def main() -> None:
    phases = qarray(3)
    target = qubit()
    x(target)  # Z eigenvalue -1
    for i in range(3):
        h(phases[i])  # qpe itself does not do this
    qpe(phases, target, z_power)
    iqpe(phases, target, z_power)  # Z is its own inverse
    for i in range(3):
        h(phases[i])
    output("restored", collect_measurements(measure_array(phases)))
    ancilla = qubit()
    hadamard_test(ancilla, target, z_control)
    output("hadamard", measure(ancilla).read())
    discard(target)
    output("once", prepare_and_measure_once(good))
    output("frequency", prepare_and_measure(good, 8))

@guppy
def qpe_readout() -> None:
    phases = qarray(3)
    target = qubit()
    x(target)
    for i in range(3):
        h(phases[i])
    qpe(phases, target, z_power)
    output("phase", collect_measurements(measure_array(phases)))
    discard(target)

if __name__ == "__main__":
    main.check()
    main.compile()
    result = main.emulator(n_qubits=5).with_seed(9).with_shots(4).run()
    for shot in result.results:
        data = shot.as_dict()
        assert data["restored"] == [False] * 3
        assert bool(data["hadamard"])
        assert bool(data["once"])
        assert data["frequency"] == 1.0
    qpe_readout.check()
    qpe_readout.compile()
    phase_result = qpe_readout.emulator(n_qubits=4).with_seed(9).run()
    assert binary_fraction(phase_result.results[0].as_dict()["phase"]) == 1.0
    print("PASS: QPE/inverse, Hadamard eigenvalue and deterministic sampling probability")
