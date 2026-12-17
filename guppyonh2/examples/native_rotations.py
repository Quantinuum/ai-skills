"""Compile-time half-turn angle; a ZZ rotation with a measurable phase effect."""
from guppylang import guppy
from guppylang.std.angles import angle
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, h, measure
from guppylang.std.qsystem import zz_phase
from _checks import check_program


@guppy
def main() -> None:
    a, b = qubit(), qubit()
    h(a)
    # Constant float expressions stay inside angle; subtraction is angle-valued.
    theta = angle(1.0 / 2.0) - angle(1.0 / 4.0)
    zz_phase(a, b, theta)
    h(a)
    output('a', measure(a).read())
    output('b', measure(b).read())


if __name__ == '__main__':
    check_program(main)
