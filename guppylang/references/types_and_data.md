# Types & Data Reference

## Primitive Types

| Type | Description | Notes |
|------|-------------|-------|
| `int` | Signed 64-bit integer | Overflows silently on arithmetic |
| `nat` | Unsigned 64-bit integer | Import from `guppylang.std.builtins` |
| `float` | 64-bit floating point | Standard IEEE 754 |
| `bool` | Boolean | `True` / `False` |
| `str` | String | Limited operations in Guppy |
| `qubit` | Quantum bit | **Linear type** — see ownership rules |

```python
from guppylang.std.builtins import nat

@guppy
def types_demo() -> None:
    a: int = 42
    b: nat = 9_223_372_036_854_775_808  # fits unsigned 64-bit
    c: float = 3.14
    d: bool = True
    e: str = "hello"
```

## Arrays

Fixed-size, homogeneous, mutable containers. **Size is part of the type.**

```python
from guppylang.std.builtins import array

@guppy
def array_basics() -> array[int, 3]:
    xs = array(1, 2, 3)       # Create with values
    xs[0] = 99                 # Mutation allowed
    return xs

# Array comprehension
@guppy
def make_range() -> array[int, 10]:
    return array(i * 2 for i in range(10))

# Nested arrays
@guppy
def nested() -> array[array[int, 2], 3]:
    return array(array(1, 2), array(3, 4), array(5, 6))
```

**Key rules:**
- `array[T, n]` — both element type `T` and size `n` are required in signatures.
- Slicing is unsupported and rejected during checking.
- Avoid negative indexing: `.check()` may accept `xs[-1]`, but execution panics with
  `Array index out of bounds`. Use `xs[len(xs) - 1]` for the last element.
- Arrays of copyable types: use `xs.copy()` to duplicate.
- Arrays of qubits: **cannot be copied**; consume them with `measure_array()` or
  `discard_array()`, or return ownership to the caller.
- For loops take ownership of the iterable: `for x in xs:` moves `xs`.
- No conditional statements in array comprehensions.

### Array Unpacking

Fixed-size arrays can be unpacked, including with a starred remainder:

```python
@guppy
def split_array() -> array[int, 2]:
    first, *tail = array(1, 2, 3)
    return tail  # array[int, 2]
```

Arrays with a generic length cannot currently be unpacked. Index them or iterate
over them instead; the following is deliberately **not** valid Guppy code:

```python
# n = guppy.nat_var("n")
# def invalid(xs: array[int, n]) -> int:
#     first, *tail = xs  # generic-length arrays cannot be unpacked
#     return first
```

### Generic Array Size

```python
n = guppy.nat_var("n")

@guppy
def sum_array(xs: array[int, n]) -> int:
    total = 0
    for i in range(n):
        total += xs[i]
    return total
```

## Tuples

Immutable, heterogeneous, fixed-length sequences.

```python
@guppy
def tuple_demo() -> tuple[int, float, str]:
    return (42, 3.14, "guppy")

@guppy
def unpack() -> int:
    a, b, c = tuple_demo()
    return a

# Star unpacking
@guppy
def star_unpack() -> array[int, 3]:
    initial, *tail = (0.01, 2, 9, 6)  # tail: array[int, 3]
    return tail
```

**Key rules:**
- Indexing must be a **literal** (known at compile time): `t[0]` OK, `t[i]` compile error.
- Create with comma-separated literals, NOT with `tuple()` keyword.
- Star unpacking only works when remaining elements share the same type.
- Tuples containing qubits are linear (can swap elements to transfer ownership).

## Structs

User-defined composite types declared with class syntax.

```python
@guppy.struct
class MyPoint:
    x: float
    y: float

@guppy
def use_struct() -> float:
    p = MyPoint(1.0, 2.0)
    return p.x + p.y
```

**Key rules:**
- Declared with `@guppy.struct` decorator.
- Cannot be created dynamically — must use class syntax.
- Fields are accessed with dot notation.
- Structs containing qubits are linear types.

### Borrowing, moving, and immutable value semantics

A plain `@guppy.struct` is mutable and non-copyable, even if every field is an
`int` or `float`. Borrow it repeatedly when a helper needs to inspect or mutate
it. Assignment moves the entire value:

```python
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
```

`second = counter` moves it; subsequently reading or mutating `counter` is a
copy violation. This rule does not depend on having a non-copyable field.

Use `@guppy.struct(frozen=True)` for immutable values. A frozen struct is copyable
only if all its fields are copyable. Thus a frozen point containing integers
can be assigned and both values reused; a frozen struct containing an `array`
or a qubit still cannot be implicitly copied. Freezing prevents field assignment,
not transitive mutation of a mutable field.

The positive patterns and negative regression tests are in
[`19_data_and_ownership.py`](../examples/19_data_and_ownership.py) and
[`test_advanced_examples.py`](../tests/test_advanced_examples.py).
For `empty_array`, frozen lookup tables, enums and aliases, read
[advanced_data.md](advanced_data.md).

### Struct Methods

Structs can define methods. Decorate each method with `@guppy` and annotate
`self` explicitly; construct a struct with its fields rather than defining a
custom `__init__`.

```python
from typing import Self

@guppy.struct
class Vector2:
    x: int
    y: int

    @guppy
    def norm_squared(self: Self) -> int:
        return self.x * self.x + self.y * self.y

@guppy
def use_method() -> int:
    return Vector2(3, 4).norm_squared()
```

Methods can also satisfy a `@guppy.protocol`; see
[`protocols.md`](protocols.md) for structural typing and generic method bounds.

## Option Type (for partial functions / error handling)

```python
from guppylang.std.option import Option, some, nothing

@guppy
def safe_divide(a: int, b: int) -> Option[float]:
    if b == 0:
        return nothing()
    return some(a / b)
```

Since Guppy has no try/except, `Option[T]` is the idiomatic way to handle operations that might fail.

## Either Type

```python
from guppylang.std.either import Either, left, right

@guppy
def classify(x: int) -> Either[str, int]:
    if x < 0:
        return left("negative")
    return right(x)
```

## Result Type

```python
from guppylang.std.err import Result, ok, err

@guppy
def parse_positive(x: int) -> Result[int, str]:
    if x <= 0:
        return err("must be positive")
    return ok(x)
```

## Type Annotations for Functions

```python
from guppylang.std.builtins import Function

@guppy
def apply(f: Function[[int], bool], x: int) -> bool:
    return f(x)
```

Use `Function` for a concrete callable signature. In v1, Python's `Callable` denotes a
protocol bound, making the enclosing function generic and unsuitable for direct
standalone compilation.

## Measurement Type

`measure()` returns a lazy `Measurement`, not a `bool`. Call `.read()` to obtain the bool
(this blocks until the outcome is available). See `quantum_operations.md`.

## Angle Type

`guppylang.std.angles.angle()` accepts a number of half-turns. The value stores that
half-turn count; converting it to `float` multiplies by π to produce radians. The
constant `pi` equals `angle(1)`.

```python
from guppylang.std.angles import pi

@guppy
def rotate(q: qubit) -> None:
    rx(q, pi)          # Full X rotation
    rz(q, pi / 4)     # T-equivalent rotation
```

Quantum rotation gates (`rx`, `ry`, `rz`, `crz`) use the `angle` type.

## Static methods (Guppy 1.1)

Put `@guppy` **above** `@staticmethod`. Use static factories instead of defining
`__init__`; name the concrete return type rather than `Self`.

```python
@guppy.struct
class Pair:
    first: int
    second: int

    @guppy
    @staticmethod
    def repeated(value: int) -> "Pair":
        return Pair(value, value)

@guppy
def factory_demo() -> int:
    p = Pair.repeated(4)
    return p.first + p.second
```

Static methods also work on `@guppy.enum` types, can be called on instances, and
can use `@guppy.comptime` above `@staticmethod`. Static protocol requirements
are not supported in 1.1. See [example 17](../examples/17_static_methods_and_arrays.py).

## Array operations in 1.1

- `xs.reverse_in_place()` mutates the order and returns `None`. For qubit arrays,
  it rearranges references; it does not apply a physical SWAP network.
- `xs.take(i)` returns `T`, not `Option[T]`. For **non-copyable** elements, it
  transfers ownership and leaves a hole; use `xs.put(value, i)` to refill it. For
  copyable elements such as `int`, it returns a copy and leaves the slot accessible
  (`is_borrowed(i)` remains false). Classical `take` compilation is fixed in 1.1.1.
- Out-of-bounds accesses and taking an already-taken non-copyable element panic.
  `try_take(i)` handles an already-taken element, not an out-of-bounds index.
- Reversal does not enable negative indexing, slicing, or copying linear elements.

```python
@guppy
def reverse_and_refill() -> array[int, 3]:
    xs = array(1, 2, 3)
    xs.reverse_in_place()
    value = xs.take(1)
    xs.put(value + 5, 1)
    return xs  # [3, 7, 1]
```
