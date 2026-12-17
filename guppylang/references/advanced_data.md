# Arrays, value types, and runtime libraries

Read this when assembling quantum registers, writing reusable data APIs, or deciding
what belongs at compile time. Executable counterparts live in
[`examples/19_data_and_ownership.py`](../examples/19_data_and_ownership.py).

## Move array elements without copying qubits

Indexing an array of qubits provides a borrow; `take(i)` transfers ownership and
leaves a hole. `put(value, i)` fills a hole and panics if that slot is occupied.
`try_take` and `try_put` provide checked alternatives (see their API for return types).
An `empty_array` starts with every slot marked taken: it is not a register of
allocated qubits. Fill each slot before accessing it.

```python
from __future__ import annotations

from guppylang import guppy
from guppylang.std.array import empty_array
from guppylang.std.builtins import array, comptime, nat, owned
from guppylang.std.quantum import qubit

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
```

The emptied source containers must still be consumed. `discard_all_taken()` checks
that all slots are empty; it does not dispose of qubits still present. The returned
register owns all the transferred qubits. This also works for zero-sized inputs.
`output()` rejects empty arrays at runtime. If both inputs are empty, consume the
resulting empty register and emit a scalar completion flag, as example 19 does.

For an operation that must temporarily own a borrowed value, consider
`guppylang.std.mem.with_owned`. Its callback consumes the value and returns
`(result, replacement)`; the replacement is written back into the borrowed place.
Use it only when the callback restores a value of the same type. Ordinary gates
need only borrowing. See [the memory API](https://docs.quantinuum.com/guppy/api/generated/guppylang.std.mem.with_owned.html).

## Read-only lookup tables and aliases

A captured Python list becomes a `frozenarray`, suitable for precomputed decoder
or calibration tables. This is different from a mutable `array`: use
`.mutable_copy()` when mutation is necessary.

```python
from guppylang import guppy
from guppylang.std.builtins import array

POPCOUNT = [0, 1, 1, 2]
Weights = guppy.type_alias("Weights", "array[float, 2]")

@guppy
def lookup(index: int) -> int:
    return POPCOUNT[index]

@guppy
def sum_weights(weights: Weights) -> float:
    return weights[0] + weights[1]
```

Aliases are transparent and take a **string** describing the type; an alias does
not create a distinct nominal type. Runtime table indices still need bounds checks.

## Enums and their current limits

Define variants with dictionaries mapping payload field names to types:

```python
from guppylang import guppy

@guppy.enum
class GateRequest:
    Idle = {}
    Rotate = {"half_turns": float}

@guppy
def make_request(half_turns: float) -> GateRequest:
    return GateRequest.Rotate(half_turns)
```

This compiles and is useful for defining and passing typed library interfaces.
Guppy 1.2 does not provide general enum pattern matching or payload extraction;
do not invent Python `match` support, `.is_rotate()`, or `.unwrap_rotate()`.
For runtime decisions that need to inspect a payload, use supported `Option`,
`Either`, or `Result` APIs, or a struct with an explicit tag. Payload ownership
still matters; freezing a containing struct does not make qubits copyable.

## Runtime math and random state

Use `guppylang.std.math` inside Guppy for `sin`, `cos`, `tan`, `exp`, `log`, `pow`,
and the other documented runtime functions. Use Python `math` inside `comptime`
when every input is known before execution. `round(value, ndigits)` supports
`nat`, `int`, and `float` in 1.2.

For reproducible classical random state held in a Guppy value, use
`guppylang.std.random.seeded_pcg32` and its `next_int`/`next_int_bounded` methods.
The platform-global RNG lives in `guppylang.std.qsystem.random`; choose deliberately
when code must run on hardware. Emulator seeding controls a different layer and
is not a replacement for seeding your algorithm's RNG.

Sources: [array guide](https://docs.quantinuum.com/guppy/language_guide/data_types/arrays.html),
[type aliases](https://docs.quantinuum.com/guppy/language_guide/data_types/aliases.html),
[decorator API](https://docs.quantinuum.com/guppy/api/decorator.html),
[random guide](https://docs.quantinuum.com/guppy/language_guide/random.html).
