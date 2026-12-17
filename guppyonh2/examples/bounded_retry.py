"""A bounded measurement retry, with explicit exhaustion rather than exit().

This is a retry-control template, not an implementation of a particular RUS gate.
"""
from guppylang import guppy
from guppylang.std.builtins import comptime, output
from guppylang.std.quantum import qubit, h, discard
from guppylang.std.qsystem import measure_and_reset
from _checks import check_program


MAX_ATTEMPTS = 4


@guppy
def main() -> None:
    ancilla = qubit()
    success = False
    attempts = 0
    for _ in range(comptime(MAX_ATTEMPTS)):
        if not success:
            h(ancilla)
            success = measure_and_reset(ancilla).read()
            attempts += 1
    discard(ancilla)
    output('success', success)
    output('exhausted', not success)
    output('attempts', attempts)


if __name__ == '__main__':
    check_program(main)
