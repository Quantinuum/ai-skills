"""Record supported Boolean, nat and nonnegative int array outputs on H2."""
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.num import nat
from guppylang.std.quantum import qubit, measure
from _checks import check_program


@guppy
def main() -> None:
    output('bools', array(True, False, True))
    output('uints', array(nat(1), nat(2), nat(3)))
    output('ints', array(4, 5, 6))
    q = qubit()
    output('probe', measure(q).read())


if __name__ == '__main__':
    check_program(main)
