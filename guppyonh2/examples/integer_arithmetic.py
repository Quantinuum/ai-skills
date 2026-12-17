"""Runtime nonnegative arithmetic, exponentiation and fixed positive divisors on H2."""
from guppylang import guppy
from guppylang.std.builtins import nat, output
from guppylang.std.qsystem.random import RNG
from guppylang.std.quantum import qubit, measure
from _checks import check_program


@guppy
def main() -> None:
    rng = RNG(11)
    value = rng.random_int_bounded(16)
    rng.discard()
    output('value', value)
    output('quotient', value // 3)
    output('remainder', value % 3)
    output('squared', value ** nat(2))
    # A measurement is required by the H2 service even for classical probes.
    q = qubit()
    output('probe', measure(q).read())


if __name__ == '__main__':
    check_program(main)
