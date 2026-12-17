"""Control a parity phase without controlling its compute/uncompute network."""

from guppylang.std.angles import angle, pi
from guppylang.std.builtins import array, control, dagger, nat, output
from guppylang.std.quantum import collect_measurements, cx, h, measure_array, qubit, rz

from guppylang import guppy


@guppy.unitary
class parity_phase:
    @guppy
    def __call__(left: qubit, right: qubit, theta: angle) -> None:
        cx(left, right)
        rz(right, theta)
        cx(left, right)

    @guppy
    def daggered(left: qubit, right: qubit, theta: angle) -> None:
        cx(left, right)
        rz(right, -theta)
        cx(left, right)

    @guppy
    def controlled[n: nat](
        left: qubit, right: qubit, theta: angle, controls: array[qubit, n]
    ) -> None:
        cx(left, right)
        with control(controls):
            rz(right, theta)
        cx(left, right)

    @guppy
    def ctrl_daggered[n: nat](
        left: qubit, right: qubit, theta: angle, controls: array[qubit, n]
    ) -> None:
        cx(left, right)
        with control(controls):
            rz(right, -theta)
        cx(left, right)


@guppy(unitary=True)
def reference(left: qubit, right: qubit, theta: angle) -> None:
    cx(left, right)
    rz(right, theta)
    cx(left, right)


@guppy
def compare(inverse: bool) -> None:
    qs = array(qubit() for _ in range(3))
    for i in range(3):
        h(qs[i])
    if inverse:
        with control(qs[0]), dagger:
            parity_phase(qs[1], qs[2], pi / 2)
        with control(qs[0]):
            reference(qs[1], qs[2], pi / 2)
    else:
        with control(qs[0]):
            parity_phase(qs[1], qs[2], pi / 2)
        with control(qs[0]), dagger:
            reference(qs[1], qs[2], pi / 2)
    for i in range(3):
        h(qs[i])
    output("bits", collect_measurements(measure_array(qs)))


@guppy
def inverse_demo() -> None:
    qs = array(qubit() for _ in range(2))
    h(qs[0])
    h(qs[1])
    parity_phase(qs[0], qs[1], pi / 2)
    with dagger:
        parity_phase(qs[0], qs[1], pi / 2)
    h(qs[0])
    h(qs[1])
    output("bits", collect_measurements(measure_array(qs)))


if __name__ == "__main__":
    emulator = compare.emulator(n_qubits=3).with_seed(7).with_shots(10)
    print("Controlled:", emulator.run(inverse=False).register_counts())
    print("Controlled inverse:", emulator.run(inverse=True).register_counts())
    print("Inverse:", inverse_demo.emulator(n_qubits=2).run().register_counts())
