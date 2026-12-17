# Reusable libraries and separate compilation

Use a `GuppyLibrary` when several functions form a public interface or when
consumers should compile against declarations and link an implementation later.
For a local helper, a regular `@guppy` function is simpler.

## Register and compile an interface

```python
from guppylang import guppy
from guppylang.library import GuppyLibrary, link_name
from guppylang.std.builtins import output

library = GuppyLibrary()

@library.register_member
@guppy
@link_name("skill_example.increment")
def increment(value: int) -> int:
    return value + 1

@guppy.declare
@link_name("skill_example.increment")
def increment_api(value: int) -> int: ...

@guppy
def consumer(value: int) -> None:
    output("answer", increment_api(value))

library.check()
package = library.compile()
emulator = consumer.emulator(n_qubits=1, libs=[package])
print(emulator.run(value=41).results)
```

This complete example is maintained in
[`examples/20_library_linking.py`](../examples/20_library_linking.py).
`register_member` returns its argument and can be used above `@guppy` as a
registration decorator. Alternatively, use `GuppyLibrary.from_members(f, g)` or
register existing definitions explicitly before compilation.

Library members become public entrypoints; dependencies not registered as members
are private. Registering a struct or enum exposes its methods too. A library may
export functions with arguments and return values. Supply concrete generic
instantiations or wrappers when a compilation boundary needs concrete types.

## Linking invariants

- Declarations use `@guppy.declare` and must match the implementation's parameter,
  return, and ownership types. Declaration stubs are authored manually.
- A declaration and its implementation link by name. Defaults depend on the Python
  module and function name. Use an explicit, stable `@link_name` when the API and
  implementation live in different modules. Place it **below** `@guppy` or
  `@guppy.declare`.
- Link against the actual compiled implementation. `consumer.compile()` alone does
  not supply the bodies of declarations. Emulator `libs=[package]` provides them.
- For an explicit HUGR link, compile a no-argument consumer wrapper and call
  `wrapper.compile().link(package)`. The parameterized `consumer` above uses
  `.emulator(...)` to wrap runtime inputs. Test the linked program as well as
  checking each side separately. Matching names alone do not establish semantic
  equivalence.
- Publish the declarations and required types alongside the compiled library.
  Compile and run a consumer test so accidental signature or link-name changes
  are detected at the boundary.

For target-specific library code, import native operations from
`std.qsystem.helios` or `std.qsystem.sol`. Use the same intended platform when
building the consumer emulator; `platform="sol"` selects Sol, while the default
is Helios. An explicit `EmulatorBuilder` owns its own platform configuration.

Source: [library guide](https://docs.quantinuum.com/guppy/language_guide/libraries.html)
and the `GuppyLibrary` API shipped with guppylang 1.2.5 (`quantinuum-nexus~=26.2.0`;
`@link_name` is also supported on `@guppy.comptime` functions since `1.2.4`).
