"""A two-way runtime index can lower to statically addressed H2 operations."""
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import qubit, h, measure, x
from _checks import check_program


@guppy
def main() -> None:
    selector = qubit()
    h(selector)
    index = int(measure(selector).read())
    qs = array(qubit() for _ in range(2))
    x(qs[index])
    a, b = qs
    output('index', index)
    output('a', measure(a).read())
    output('b', measure(b).read())


if __name__ == '__main__':
    check_program(main)
