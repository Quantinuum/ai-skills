"""Platform RNG draws and bounded choices of gates on a fixed qubit.

hugr-qir 0.4.2 zero-extends raw H2 QIR draws to
[0, 2**32). See references/rng_and_shots.md before using sign-dependent
branches or validating retrieved H2 results. The default run compiles only.
"""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.qsystem.random import RNG
from guppylang.std.quantum import qubit, x, measure
from _checks import check_program


@guppy
def main() -> None:
    rng = RNG(11)
    raw = rng.random_int()
    choice = rng.random_int_bounded(4)
    rng.discard()
    q = qubit()
    # The operand is always q; a runtime integer selects gates, not an ion index.
    if choice == 1 or choice == 3:
        x(q)
    output('raw', raw)
    output('choice', choice)
    output('bit', measure(q).read())


if __name__ == '__main__':
    check_program(main)
