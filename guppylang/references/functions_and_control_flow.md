# Functions & Control Flow Reference

## Defining Functions

Every Guppy function requires the `@guppy` decorator and full type annotations.

```python
from guppylang import guppy
from guppylang.std.quantum import qubit, h, x

@guppy
def my_subroutine(q: qubit) -> None:
    h(q)
    x(q)
```

## Entrypoint Functions

Use a concrete function with no parameters for `.compile()` / `.compile_entrypoint()`.
The local `.emulator()` wrapper also accepts supported classical runtime arguments;
pass them by name to `.run(...)`. See [emulator.md](emulator.md).
Use `.compile_function()` for reusable functions and [libraries.md](libraries.md)
for separately compiled interfaces. A quantum-returning helper still needs an
executable wrapper that consumes its qubits.

```python
@guppy
def main() -> None:
    q = qubit()
    h(q)
    output("m", measure(q).read())

# Compile
package = main.compile()

# Emulate
sim = main.emulator(n_qubits=1).stabilizer_sim().run()
```

## First-Class Functions

Functions can be bound to variables and passed around as values.

```python
@guppy
def increment(n: int) -> int:
    return n + 1

@guppy
def use_function() -> None:
    f = increment
    f(100)
```

## Higher-Order Functions

Functions can take functions as arguments and return functions.

```python
from guppylang.std.builtins import Function

@guppy
def apply(f: Function[[int], bool], x: int) -> bool:
    return f(x)

@guppy
def demo() -> None:
    def is_even(n: int) -> bool:
        return n % 2 == 0

    apply(is_even, 42)
```

Use `Function` when the callable signature must be concrete. Python's `Callable` is a
protocol bound in v1, so it makes the enclosing function generic.

**Limitation:** Runtime Guppy closures and partial application are NOT currently supported.

## Function Overloading (Static Dispatch)

```python
@guppy
def make_plus() -> qubit:
    q = qubit()
    h(q)
    return q

@guppy
def apply_h(q: qubit) -> None:
    h(q)

@guppy.overload(make_plus, apply_h)
def do_h(): ...

@guppy
def main() -> None:
    q = qubit()
    do_h(q)          # dispatches to apply_h (takes qubit arg)
    q2 = do_h()      # dispatches to make_plus (no args, returns qubit)
    measure(q).read()
    measure(q2).read()
```

The compiler resolves which overload to use based on the call signature at compile time.

## Control Flow

### If / Else / Elif

```python
@guppy
def conditional(q: qubit @owned) -> str:
    if measure(q).read():
        return "Measured 1!"
    else:
        return "Measured 0!"
```

### For Loops

```python
from guppylang.std.builtins import array

n = guppy.nat_var("n")

@guppy
def entangle_chain(qs: array[qubit, n]) -> None:
    h(qs[0])
    for i in range(n):
        if i != 0:
            cx(qs[0], qs[i])
```

**Important:** `for x in xs:` takes ownership of `xs`. If you need the container afterward,
iterate by index: `for i in range(len(xs)):`.

### While Loops

```python
@guppy
def repeat_until_success() -> None:
    while True:
        q = qubit()
        x(q)
        if measure(q).read():
            break
        # else: loop again
```

### Break, Continue, Early Return

All work as expected inside loops.

```python
@guppy
def loop_control() -> int:
    total = 0
    for i in range(100):
        if i > 10:
            break
        if i % 2 == 0:
            continue
        total += i
    return total
```

### Recursion

```python
@guppy
def repeat_until_success_rec() -> None:
    q = qubit()
    x(q)
    if not measure(q).read():
        repeat_until_success_rec()
    # Success — qubit measured 1
```

## Program Termination

### `exit(msg)` — End current shot, continue to next

```python
from guppylang.std.builtins import exit

@guppy
def postselect(q: qubit @owned) -> None:
    if not measure(q).read():
        exit("Postselection rejected")  # discard this shot
```

### `panic(msg)` — End execution entirely with error

```python
from guppylang.std.builtins import panic

@guppy
def critical_check(idx: int) -> None:
    if idx < 0:
        panic("Index must be non-negative")
```

**Note:** Panics cannot be caught — there is no try/except in Guppy.
Use `Option[T]` for recoverable errors.

## Generic Functions (Polymorphism)

```python
n = guppy.nat_var("n")

@guppy
def apply_h_all(qs: array[qubit, n]) -> None:
    for i in range(n):
        h(qs[i])
```

The size `n` is resolved at compile time when the function is called with a
concrete array.

## Range reversal (Guppy 1.1)

`Range.__reversed__()` **mutates** the range and returns `None`. Python's
`reversed(...)` builtin is still unsupported. A statically sized `range(n)` can
produce a `SizedIter`, so do not assume it has every `Range` method. For example,
use a range constructed from runtime arguments:

```python
@guppy
def descending(start: int, stop: int, step: int) -> None:
    r = range(start, stop, step)
    r.__reversed__()
    for i in r:
        output("i", i)

# Emits 5, 3, 1.
result = descending.emulator(n_qubits=1).run(start=1, stop=7, step=2)
```

A zero range step panics in 1.1. Validate runtime steps before constructing ranges
when zero is a possible input. See [example 17](../examples/17_static_methods_and_arrays.py).
