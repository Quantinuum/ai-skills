"""Guppy-valid programs that cannot compile for H2, intentionally."""
from guppylang import guppy
from guppylang.std.builtins import array, exit, output
from guppylang.std.quantum import qubit, h, measure, x
from guppylang.std.qsystem.random import RNG
from guppylang.std.platform import barrier
from hugr_qir.hugr_to_qir import to_qir_str


@guppy
def no_outputs() -> None:
    q = qubit()
    _ = measure(q).read()


@guppy
def measurement_free() -> None:
    output('only_classical', 42)


@guppy
def conditional_output() -> None:
    q = qubit()
    h(q)
    m = measure(q).read()
    if m:
        output('hit', m)


@guppy
def duplicate_output_tag() -> None:
    q = qubit()
    m = measure(q).read()
    output('same', m)
    output('same', 1)


@guppy
def unbounded_retry() -> None:
    while True:
        q = qubit()
        h(q)
        if measure(q).read():
            break
    output('done', True)


@guppy
def postselect_exit() -> None:
    q = qubit()
    h(q)
    m = measure(q).read()
    if m:
        exit('postselected', 1)
    output('m', m)


@guppy
def dynamic_index() -> None:
    rng = RNG(11)
    index = rng.random_int_bounded(4)
    rng.discard()
    qs = array(qubit() for _ in range(4))
    x(qs[index])
    a, b, c, d = qs
    output('a', measure(a).read())
    output('b', measure(b).read())
    output('c', measure(c).read())
    output('d', measure(d).read())


@guppy
def runtime_divisor() -> None:
    rng = RNG(11)
    value = rng.random_int_bounded(16)
    divisor = rng.random_int_bounded(3) + 1
    rng.discard()
    output('quotient', value // divisor)
    q = qubit()
    output('probe', measure(q).read())


@guppy
def negative_pow_exponent() -> None:
    rng = RNG(11)
    exp = rng.random_int_bounded(4) - 2
    rng.discard()
    output('power', 2 ** exp)
    q = qubit()
    output('probe', measure(q).read())


@guppy
def non_qubit_barrier() -> None:
    q = qubit()
    barrier(q, 1)
    output('probe', measure(q).read())


if __name__ == '__main__':
    for name, program, expected in [
        ('no_outputs', no_outputs, 'Program has no outputs'),
        ('measurement_free', measurement_free, 'Program has no quantum measurements'),
        ('conditional_output', conditional_output, 'Detected conditional output tag'),
        ('duplicate_output_tag', duplicate_output_tag, 'Duplicate result tag'),
        ('unbounded_retry', unbounded_retry, 'Loop cannot be unrolled'),
        ('postselect_exit', postselect_exit, 'Runtime panics are unsupported'),
        ('dynamic_index', dynamic_index, 'Index out of bounds'),
        ('runtime_divisor', runtime_divisor, 'divisor whose value could not be determined at compile time'),
        ('negative_pow_exponent', negative_pow_exponent, 'Negative exponent not supported'),
        ('non_qubit_barrier', non_qubit_barrier, 'barriers cannot contain non-qubit types'),
    ]:
        program.check()
        package = program.compile()  # These must pass Guppy before QIR rejection.
        try:
            to_qir_str(package)
        except ValueError as error:
            # The adapter reports both known unsupported features and unexpected
            # compiler failures as ValueError. Do not count a panic as success.
            assert 'unexpectedly' not in str(error), str(error)
            assert expected in str(error), str(error)
            print(f'PASS: {name} rejected: {str(error).splitlines()[0]}')
        else:
            raise AssertionError(f'{name} now compiles: reassess restriction')
