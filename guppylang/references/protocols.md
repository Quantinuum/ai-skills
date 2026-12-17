# Protocols Reference

## Overview

Protocols (new in v1.0) bring **structural typing** — "duck typing" — to Guppy. A
protocol lists method signatures; any type that has those methods satisfies it
automatically. There is no `implements` clause and no registration step.

```python
from typing import Self
from guppylang import guppy

@guppy.protocol
class Duck:
    @guppy.require
    def quack(self: Self) -> str: ...
```

Protocols exist to bound generic type parameters. Guppy has no runtime classes and no
inheritance, so protocols are how you write a function that works over "anything with
this operation".

## Declaring a protocol

- Decorate a class with `@guppy.protocol`.
- The class must have **no fields**.
- Mark each required method with `@guppy.require`.
- Every method takes `self` as its first argument.
- Method bodies must be empty (`...`). **Default implementations are not supported.**

```python
@guppy.protocol
class Scaler:
    @guppy.require
    def scale(self: Self, k: int) -> int: ...
```

### Generic protocols

Protocols and their methods can take type parameters, including `nat` parameters:

```python
from guppylang.std.builtins import array, nat
from guppylang.std.quantum import qubit

@guppy.protocol
class StatePrep[N: nat]:
    @guppy.require
    def prep(self: Self) -> array[qubit, N]: ...
```

## Implementing a protocol

Nothing to declare — just define matching methods on a struct. Signatures must match
exactly.

```python
@guppy.struct(frozen=True)
class LittleGrebe:
    @guppy
    def quack(self: Self) -> str:
        return "weet-weet-weet"
```

`LittleGrebe` now satisfies `Duck`.

## Using protocols as bounds

The explicit form puts the protocol in the type parameter's bound:

```python
@guppy
def consume_duck_and_quack[T: Duck](t: T) -> str:
    return t.quack()
```

### Shorthand

Using a protocol name directly as a parameter type means the same thing:

```python
@guppy
def shorthand(d: Duck) -> str:
    return d.quack()

# expands to: def shorthand[T: Duck](d: T) -> str
```

### Multiple bounds

Combine protocols with each other and with the `Copy` / `Drop` marker bounds. Note
`Copy` and `Drop` come from `guppylang.std.lang`, not `std.builtins`:

```python
from guppylang.std.lang import Copy, Drop

@guppy
def multi_bound[T: (Duck, Copy, Drop)](t: T) -> str:
    a = t          # allowed because of Copy
    return a.quack()
```

## Failure mode

Passing a type that lacks a required method is rejected at the call site:

```python
@guppy.struct(frozen=True)
class Rock:
    @guppy
    def roll(self: Self) -> str:
        return "nope"

@guppy
def broken() -> str:
    return consume_duck_and_quack(Rock())
```

> `Error: Protocol member implementation missing`

You will also see this error when passing a function with insufficient modifier
capabilities to a `Controllable` / `Daggerable` / `Unitary` parameter — those types
are protocols too. See `./modifiers.md`.

## Dunder protocols and built-in types

Protocols can require dunder methods, and built-in types satisfy them automatically:

```python
@guppy.protocol
class Addable:
    @guppy.require
    def __add__(self: Self, other: Self) -> Self: ...

@guppy
def add_two[T: Addable](x: T, y: T) -> T:
    return x.__add__(y)

@guppy
def add_ints() -> int:
    return add_two(2, 3)      # int satisfies Addable
```

### Limitation: no operator sugar in generic functions

Requiring `__add__` does **not** let you write `x + y` on a generic `T`:

```python
@guppy
def add_sugar[T: Addable](x: T, y: T) -> T:
    return x + y              # Error: Operator not defined
```

Call the dunder explicitly (`x.__add__(y)`) inside generic code.

## Worked example: pluggable state preparation

A generic protocol lets a routine accept any state-preparation strategy:

```python
from guppylang.std.builtins import Function, array, nat, output
from guppylang.std.quantum import h, measure_array, qubit

@guppy.protocol
class StatePrep[N: nat]:
    @guppy.require
    def prep(self: Self) -> array[qubit, N]: ...

@guppy.struct(frozen=True)
class DummyStatePrep[N: nat]:
    @guppy
    def prep(self: Self) -> array[qubit, N]:
        return array(qubit() for _ in range(N))

@guppy
def process[N: nat](
    p: StatePrep[N], hadamard_test: Function[[array[qubit, N]], None]
) -> None:
    qs = p.prep()
    hadamard_test(qs)
    b = measure_array(qs)[0]
    output("ancilla_measurement", b.read())

@guppy
def all_h[N: nat](qs: array[qubit, N]) -> None:
    for i in range(N):
        h(qs[i])

@guppy
def main() -> None:
    process(DummyStatePrep[3](), all_h)
```

Note the explicit type application `DummyStatePrep[3]()` when constructing a generic
struct, and that a borrowed qubit array is iterated by index (`for i in range(N)`),
not by `for q in qs` — the latter would try to take ownership.

## `Callable` is a protocol

In v1.0 `Callable` is treated as a protocol. A parameter annotated `Callable`
introduces a type parameter bounded by it. For ordinary function values prefer the
`Function[[Args], Ret]` alias (from `guppylang.std.builtins`); for functions you
intend to modify, use `Controllable` / `Daggerable` / `Unitary`.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Giving a protocol fields | Protocols must have no fields — put them on the implementing struct |
| Using `@guppy.declare` inside `@guppy.protocol` (`1.2.4+`) | Protocol methods must use `@guppy.require`, and `@guppy.require` cannot be used inside `@guppy.struct` |
| Writing a method body | Bodies must be `...`; no default implementations |
| Omitting `self` | Every `@guppy.require` method needs `self` first |
| `from guppylang.std.builtins import Copy, Drop` | They live in `guppylang.std.lang` |
| `x + y` on a generic `T: Addable` | Call `x.__add__(y)` explicitly |
| `DummyStatePrep()` for a generic struct | Apply the parameter: `DummyStatePrep[3]()` |
| `for q in qs` over a borrowed qubit array | Index it: `for i in range(N): ... qs[i]` |
