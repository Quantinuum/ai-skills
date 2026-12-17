"""Bell correlations in Z and X; both detect errors that Z alone misses."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, h, cx, measure
from _checks import check_program


@guppy
def main() -> None:
    a, b = qubit(), qubit()
    h(a)
    cx(a, b)
    output('z0', measure(a).read())
    output('z1', measure(b).read())
    c, d = qubit(), qubit()
    h(c)
    cx(c, d)
    h(c)
    h(d)
    output('x0', measure(c).read())
    output('x1', measure(d).read())


if __name__ == '__main__':
    check_program(main)
