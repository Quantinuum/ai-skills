"""Version-sensitive RandomAdvance probe: hugr-qir 0.4.2 rejects QIR lowering.

A recognized unsupported operation is reported separately from a successful
conversion. If supported, validate on the target H2 syntax checker before execution.
"""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.qsystem.random import RNG
from guppylang.std.quantum import qubit, measure
from hugr_qir.hugr_to_qir import to_qir_bytes
from _checks import check_program


@guppy
def main() -> None:
    rng = RNG(11)
    first = rng.random_int()
    rng.random_advance(1)
    advanced = rng.random_int()
    rng.random_advance(-1)
    replay = rng.random_int()
    rng.discard()
    q = qubit()
    output('first', first)
    output('advanced', advanced)
    output('replay', replay)
    output('probe', measure(q).read())


if __name__ == '__main__':
    main.check()
    package = main.compile()
    try:
        to_qir_bytes(package)
    except ValueError as error:
        if 'Unsupported random operation: RandomAdvance' not in str(error):
            raise
        print('UNSUPPORTED: installed H2 compiler rejects RandomAdvance; no runtime check')
    else:
        check_program(main)
