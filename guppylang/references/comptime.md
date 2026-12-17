# Comptime (Compile-Time Expressions) Reference

## Overview

Guppy programs are compiled, not interpreted. By default, `for` loops and other
control flow execute at **runtime** on the quantum device. The `comptime` feature
lets you specify that certain expressions or functions should execute at
**compile time** (by the Python interpreter), enabling metaprogramming and
precomputation.

## Comptime Expressions

Wrap any Python expression in `comptime(...)` to evaluate it at compile time.
Python names are captured implicitly: use `range(N)` or iterate a precomputed
`edges` list directly. Keep `comptime(...)` for expressions needing Python
evaluation, such as `list(g.edges)` or type-level arithmetic.

```python
from guppylang.std.builtins import comptime, array
from guppylang.std.quantum import qubit, cx

import networkx as nx

g = nx.erdos_renyi_graph(n=20, p=0.2)

@guppy
def apply_edges(qs: array[qubit, 20]) -> None:
    for i, j in comptime(list(g.edges)):
        cx(qs[i], qs[j])
```

**Key rules:**
- `comptime(...)` expressions have access to all outer Python variables in scope.
- The result must be a Guppy-compatible type: numbers, bools, tuples, or lists thereof.
- Python lists become immutable Guppy arrays.
- Complex Python objects (e.g., `g.edges`) must be converted to lists first.

### Generic type-level arithmetic

Guppy 1.2 supports arithmetic on generic natural-number parameters using
`comptime` in annotations. Postpone annotation evaluation with
`from __future__ import annotations`, or quote the annotation:

```python
from guppylang import guppy
from guppylang.std.builtins import array, comptime, nat
from guppylang.std.lang import Copy

@guppy
def double[T: Copy, n: nat](xs: array[T, n]) -> array[T, "comptime(2 * n)"]:
    return array(xs[i // 2] for i in range(comptime(2 * n)))
```

Declare generic parameters locally; `T`, `n`, and `L` are not exported by
`guppylang.std.array` in 1.2.

## Comptime Functions

Mark an entire function as compile-time with `@guppy.comptime`.

```python
from guppylang.std.quantum import cx

@guppy.comptime
def ladder(qs: array[qubit, 4]) -> None:
    for q1, q2 in zip(qs[1:], qs[:-1]):
        print("Applying CX")  # Prints at compile time!
        cx(q1, q2)
```

Inside comptime functions:
- Use Python features such as slicing, zip, and external libraries on values
  known during tracing. Ordinary scalar parameters may remain dynamic Guppy
  values: Python cannot branch on a traced `bool` merely because a call passes a
  literal. Capture a Python configuration value for static branches, or use a
  regular `@guppy` helper for runtime branching.
- `print()` executes at compile time (useful for debugging circuit generation).
- Arrays and Python lists are interchangeable.
- The function body is "unrolled" at compile time into concrete Guppy operations.

### Comptime Function Example: Dynamic Circuit Generation

```python
@guppy.comptime
def create_circuit(qs: array[qubit, 4]) -> None:
    import random
    random.seed(42)
    for i in range(4):
        if random.random() > 0.5:
            h(qs[i])
        else:
            x(qs[i])
```

### Generic Comptime Functions

Comptime functions can be generic over symbolic array lengths. Guppy specializes the
function at each concrete call site, and multiple sizes may coexist in one program:

```python
from guppylang import guppy
from guppylang.std.builtins import array, nat
from guppylang.std.quantum import cx, discard_array, qubit

@guppy.comptime
def generic_ladder[n: nat](qs: array[qubit, n]) -> None:
    for q1, q2 in zip(qs[1:], qs[:-1]):
        cx(q1, q2)

@guppy
def use_two_sizes() -> None:
    qs3 = array(qubit() for _ in range(3))
    qs5 = array(qubit() for _ in range(5))
    generic_ladder(qs3)
    generic_ladder(qs5)
    discard_array(qs3)
    discard_array(qs5)
```

## Limitations

### Comptime Values Must Be Guppy-Compatible

Only numbers, bools, strings, tuples, and lists thereof can cross the
comptime/runtime boundary. Arbitrary Python objects will cause a compile error.

```python
# WRONG
@guppy
def bad(qs: array[qubit, 20]) -> None:
    for i, j in comptime(g.edges):  # Error: g.edges is a networkx type
        cx(qs[i], qs[j])

# RIGHT
@guppy
def good(qs: array[qubit, 20]) -> None:
    for i, j in comptime(list(g.edges)):  # Convert to list first
        cx(qs[i], qs[j])
```

## Runtime vs Compile-Time Trade-offs

| Aspect | Runtime (`@guppy`) | Compile-time (`comptime` / `@guppy.comptime`) |
|--------|-------------------|----------------------------------------------|
| Loop unrolling | No — loop runs on device | Yes — loop unrolled at compile time |
| Program size | Constant regardless of iterations | Grows with unrolled iterations |
| Python features | Guppy subset only | Full Python |
| External libraries | Not available | Available |
| Array slicing | Not available | Available |
| `print()` | Not available | Works (at compile time) |
