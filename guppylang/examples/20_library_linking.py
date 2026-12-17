"""Compile a reusable library, register members, and link a declared interface."""

from guppylang.library import GuppyLibrary, link_name
from guppylang.std.builtins import output

from guppylang import guppy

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


if __name__ == "__main__":
    library.check()
    package = library.compile()
    emulator = consumer.emulator(n_qubits=1, libs=[package])
    print(emulator.run(value=41).results)
