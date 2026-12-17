"""Mid-circuit measure/reset preserves the qubit; consuming measure does not."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, h, x, measure
from guppylang.std.qsystem import measure_and_reset
from _checks import check_program


@guppy
def conditional_x(q: qubit, bit: bool) -> None:
    if bit:
        x(q)


@guppy
def main() -> None:
    q = qubit()
    h(q)
    bit = measure_and_reset(q).read()
    conditional_x(q, bit)
    output('mid', bit)
    output('final', measure(q).read())


if __name__ == '__main__':
    check_program(main)
