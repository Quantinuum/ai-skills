"""Inspect executed branches and debug panics with minimal optimization."""

from guppylang.emulator import EmulatorError
from guppylang.std.builtins import output, panic
from guppylang.std.quantum import measure, qubit, x

from guppylang import guppy


@guppy
def conditional(enabled: bool) -> None:
    q = qubit()
    if enabled:
        x(q)
    output("bit", measure(q).read())


@guppy
def require_positive(value: int) -> None:
    if value <= 0:
        panic("value must be positive")
    output("value", value)


if __name__ == "__main__":
    emulator = conditional.emulator(n_qubits=1).with_trace().with_metrics()
    results = emulator.run_per_shot([{"enabled": False}, {"enabled": True}])
    print("Results:", results.results)
    print("Traces:", results.traces())
    print("Circuits:", results.circuits())
    print("Metrics:", results.metrics())

    debug = require_positive.with_minimal_opt().emulator(n_qubits=1, debug_mode=True)
    try:
        debug.run(value=0)
    except EmulatorError as error:
        print("Expected failure:", error)
