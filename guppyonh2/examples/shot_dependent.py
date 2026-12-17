"""Shot index drives a deterministic gate pattern and a platform RNG seed."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.qsystem.random import RNG
from guppylang.std.qsystem.utils import get_current_shot
from guppylang.std.quantum import qubit, x, measure
from _checks import check_program


@guppy
def main() -> None:
    shot = get_current_shot()
    odd = shot % 2 == 1
    q = qubit()
    if odd:
        x(q)
    # Seed from the reported shot index rather than host-side simulation settings.
    rng = RNG(shot + 11)
    choice = rng.random_int_bounded(4)
    rng.discard()
    output('shot', shot)
    output('odd', odd)
    output('choice', choice)
    output('bit', measure(q).read())


if __name__ == '__main__':
    check_program(main)
