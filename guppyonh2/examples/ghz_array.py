"""Fixed arrays, helper borrowing, static loops, and array output on H2."""
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import qubit, h, cx, measure_array, collect_measurements
from _checks import check_program


@guppy
def prepare(qs: array[qubit, 4]) -> None:
    h(qs[0])
    for i in range(3):
        cx(qs[i], qs[i + 1])


@guppy
def main() -> None:
    qs = array(qubit() for _ in range(4))
    prepare(qs)
    output('bits', collect_measurements(measure_array(qs)))


if __name__ == '__main__':
    check_program(main)
