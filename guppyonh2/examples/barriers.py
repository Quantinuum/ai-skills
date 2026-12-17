"""H2 barriers accept individual qubits and qubit arrays."""
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.platform import barrier
from guppylang.std.quantum import qubit, h, measure_array, collect_measurements
from _checks import check_program


@guppy
def main() -> None:
    qs = array(qubit() for _ in range(2))
    h(qs[0])
    barrier(qs[0])
    h(qs[0])
    barrier(qs)
    output('bits', collect_measurements(measure_array(qs)))


if __name__ == '__main__':
    check_program(main)
