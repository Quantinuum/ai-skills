"""Recursion must have a statically expandable depth for H2 QIR."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, x, measure
from _checks import check_program


@guppy
def flip_n(q: qubit, n: int) -> None:
    if n > 0:
        x(q)
        flip_n(q, n - 1)


@guppy
def main() -> None:
    q = qubit()
    flip_n(q, 3)  # Depth known during compilation; ideal bit is True.
    output('bit', measure(q).read())


if __name__ == '__main__':
    check_program(main)
