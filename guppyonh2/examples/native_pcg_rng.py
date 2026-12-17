"""Seeded local PCG32, based on hugr-qir's native-pcg-random example.

This fixed program seed reinitializes the same local sequence on every shot.
A measured zero-state probe satisfies the H2 service measurement requirement;
it does not establish runtime PCG support when the draws are constant-folded.
"""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.num import nat
from guppylang.std.random import seeded_pcg32
from guppylang.std.quantum import qubit, measure
from _checks import check_program


@guppy
def main() -> None:
    rng = seeded_pcg32(nat(7))
    output('pcg_bounded', rng.next_int_bounded(nat(6)))
    output('pcg_next', rng.next_int())
    output('pcg_third', rng.next_int())
    independent = seeded_pcg32(nat(7))
    output('repeat_bounded', independent.next_int_bounded(nat(6)))
    output('repeat_next', independent.next_int())
    output('pcg_fourth', rng.next_int())
    probe = qubit()
    output('probe', measure(probe).read())


def reference_sequence(seed):
    """PCG XSH-RR 64/32 reference recurrence with explicit word masking."""
    mask64, mask32 = (1 << 64) - 1, (1 << 32) - 1
    increment = (seed << 1) | 1
    state = 0

    def draw():
        nonlocal state
        old = state
        state = (old * 6364136223846793005 + increment) & mask64
        word = (((old >> 18) ^ old) >> 27) & mask32
        rotation = old >> 59
        return ((word >> rotation) | (word << ((-rotation) & 31))) & mask32

    draw()
    state = (state + 42) & mask64
    draw()
    threshold = ((1 << 32) - 6) % 6
    roll = draw()
    while roll < threshold:
        roll = draw()
    signed = lambda word: word if word < (1 << 31) else word - (1 << 32)
    return roll % 6, signed(draw()), signed(draw()), signed(draw())


if __name__ == '__main__':
    check_program(main)
