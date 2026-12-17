"""Guppy 1.1: static factories, inline hints, array and range operations."""

from guppylang import guppy
from guppylang.decorator import inline
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, measure_array, qubit, x


@guppy.struct
class Pair:
    first: int
    second: int

    @guppy
    @staticmethod
    def repeated(value: int) -> "Pair":
        return Pair(value, value)


@guppy
@inline("best_effort")
def encode(a: int, b: int) -> int:
    return 10 * a + b


@guppy
def array_demo() -> None:
    pair = Pair.repeated(4)
    output("factory", encode(pair.first, pair.second))
    values = array(1, 2, 3)
    values.reverse_in_place()
    output("reversed", values)
    # take returns the element directly, not an Option. For copyable int
    # elements the slot stays accessible; put replaces its value.
    middle = values.take(1)
    values.put(middle + 5, 1)
    output("refilled", values)
    qs = array(qubit(), qubit(), qubit())
    x(qs[0])
    qs.reverse_in_place()  # Reorders owned references; does not emit SWAP gates.
    output("qubits", collect_measurements(measure_array(qs)))


@guppy
def reverse_range(start: int, stop: int, step: int) -> None:
    r = range(start, stop, step)  # Runtime arguments give a Range, not SizedIter.
    r.__reversed__()  # Mutates in place and returns None in Guppy 1.1.
    for i in r:
        output("i", i)


if __name__ == "__main__":
    array_demo.check()
    result = array_demo.emulator(n_qubits=3).with_seed(1).run()
    shot = next(iter(result.collated_shots()))
    assert shot == {"factory": [44], "reversed": [[3, 2, 1]],
                    "refilled": [[3, 7, 1]], "qubits": [[0, 0, 1]]}, shot
    print(shot)
    reverse_range.check()
    result = reverse_range.emulator(n_qubits=1).run(start=1, stop=7, step=2)
    shot = next(iter(result.collated_shots()))
    assert shot["i"] == [5, 3, 1], shot
    print(shot)
