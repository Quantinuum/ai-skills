"""Move linear array elements, reuse live qubits, and choose struct value semantics."""

from __future__ import annotations

from guppylang.std.array import empty_array
from guppylang.std.builtins import array, comptime, nat, output, owned
from guppylang.std.math import cos, sin
from guppylang.std.quantum import (
    collect_measurements,
    discard_array,
    measure,
    measure_array,
    project_z,
    qubit,
    reset,
    x,
)

from guppylang import guppy


@guppy
def join[n: nat, m: nat](
    left: array[qubit, n] @ owned, right: array[qubit, m] @ owned
) -> array[qubit, comptime(n + m)]:
    combined = empty_array[qubit, comptime(n + m)]()
    for i in range(n):
        combined.put(left.take(i), i)
    for j in range(m):
        combined.put(right.take(j), n + j)
    left.discard_all_taken()
    right.discard_all_taken()
    return combined


@guppy
def join_demo() -> None:
    left = array(qubit() for _ in range(2))
    right = array(qubit() for _ in range(1))
    x(left[1])
    x(right[0])
    combined = join(left, right)
    output("bits", collect_measurements(measure_array(combined)))


@guppy
def reset_demo() -> None:
    q = qubit()
    x(q)
    reset(q)
    output("after_reset", measure(q).read())


@guppy
def retain_measurement_demo() -> None:
    q = qubit()
    x(q)
    output("before_reset", project_z(q).read())
    reset(q)
    output("after_reset", measure(q).read())


@guppy.struct
class Counter:
    value: int


@guppy
def read_counter(counter: Counter) -> int:
    return counter.value


@guppy
def borrow_twice() -> int:
    counter = Counter(2)
    return read_counter(counter) + read_counter(counter)


@guppy.struct(frozen=True)
class Point:
    x: int


@guppy
def copy_frozen() -> int:
    first = Point(3)
    second = first
    return first.x + second.x


@guppy.enum
class GateRequest:
    Idle = {}  # noqa: RUF012 - Guppy enum variant declaration
    Rotate = {"half_turns": float}  # noqa: RUF012 - Guppy enum variant declaration


@guppy
def make_request(half_turns: float) -> GateRequest:
    return GateRequest.Rotate(half_turns)


@guppy
def data_demo() -> None:
    output("borrowed", borrow_twice())
    output("frozen", copy_frozen())


# Python lists captured by Guppy are immutable frozenarray lookup tables.
POPCOUNT = [0, 1, 1, 2]
Weights = guppy.type_alias("Weights", "array[float, 2]")


@guppy
def lookup(index: int) -> int:
    return POPCOUNT[index]


@guppy
def sum_weights(weights: Weights) -> float:
    return weights[0] + weights[1]


@guppy
def join_edge_cases() -> None:
    left_empty: array[qubit, 0] = array()
    right = array(qubit())
    output("left_empty", collect_measurements(measure_array(join(left_empty, right))))
    left = array(qubit())
    right_empty: array[qubit, 0] = array()
    output("right_empty", collect_measurements(measure_array(join(left, right_empty))))
    first_empty: array[qubit, 0] = array()
    second_empty: array[qubit, 0] = array()
    discard_array(join(first_empty, second_empty))
    output("both_empty", True)


@guppy
def classical_demo(theta: float) -> None:
    output("lookup", lookup(3))
    output("total", sum_weights(array(-2.0, 3.0)))
    sine, cosine = sin(theta), cos(theta)
    output("trig_norm", sine * sine + cosine * cosine)
    output("rounded", round(theta, 2))


if __name__ == "__main__":
    make_request.compile_function()
    for program in (
        join_demo,
        join_edge_cases,
        reset_demo,
        retain_measurement_demo,
        data_demo,
    ):
        program.check()
        print(program.emulator(n_qubits=3).run().results)
    print(classical_demo.emulator(n_qubits=1).run(theta=0.456).results)
