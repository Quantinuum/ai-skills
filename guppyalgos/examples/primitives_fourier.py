"""Coherent QFT inverse and semiclassical readout agree on a basis input."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import x, collect_measurements, measure_array, discard_array
from guppyalgos.utils import qarray
from guppyalgos.primitives.subroutines.qft.qft import qft, iqft
from guppyalgos.primitives.measurement.qft_and_measure import iqft_and_measure

@guppy
def main() -> None:
    qs = qarray(3)
    x(qs[0])
    x(qs[2])  # little-endian 5
    qft(qs)
    iqft(qs)
    output("coherent", collect_measurements(measure_array(qs)))
    rs = qarray(3)
    x(rs[0])
    x(rs[2])
    qft(rs)
    output("dynamic", iqft_and_measure(rs))
    discard_array(rs)  # dynamic readout projects borrowed qubits; ownership remains

if __name__ == "__main__":
    main.check()
    main.compile()
    for shot in main.emulator(n_qubits=8).with_shots(8).with_seed(7).run().results:
        assert shot.as_dict()["coherent"] == [True, False, True]
        assert shot.as_dict()["dynamic"] == [True, False, True]
    print("Coherent and dynamic Fourier readout passed")
