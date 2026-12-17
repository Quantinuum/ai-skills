"""Guppy 1.1 public emulator APIs. Everything here runs locally."""

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.emulator.exceptions import EmulatorBuildError, EmulatorError
from guppylang.std.builtins import output, panic
from guppylang.std.quantum import measure, qubit, x


@guppy
def bit_program(flip: bool) -> None:
    q = qubit()
    if flip:
        x(q)
    output("bit", measure(q).read())


@guppy
def serialized_program() -> None:
    output("answer", 42)


@guppy
def require_nonnegative(value: int) -> None:
    if value < 0:
        panic("value must be nonnegative")


@guppy
def checked_program(value: int) -> None:
    require_nonnegative(value)
    output("value", value)


if __name__ == "__main__":
    emu = (bit_program.with_target_platform("helios").emulator(n_qubits=1)
           .with_seed(7).with_trace().with_metrics())
    result = emu.run_per_shot([{"flip": False}, {"flip": True}])
    assert [dict(s.entries)["bit"] for s in result.results] == [0, 1]
    assert len(result.traces()) == len(result.circuits()) == len(result.metrics()) == 2
    print("Runtime arguments, per-shot traces, circuits, and metrics verified")

    legacy = emu.with_seed(7, mode="legacy").run(flip=True)
    assert dict(legacy.results[0].entries)["bit"] == 1

    # New in 1.1.1: the public builder also accepts serialized HUGR bytes.
    package = serialized_program.compile()
    result = EmulatorBuilder().build(package.to_bytes(), n_qubits=1).run()
    assert dict(result.results[0].entries)["answer"] == 42
    print("Serialized package bytes verified")

    try:
        checked_program.emulator(n_qubits=1, debug_mode=True)
    except EmulatorBuildError as exc:
        assert "minimal optimization" in str(exc)
    else:
        raise AssertionError("Debug emulation with default optimization must fail")

    debug = checked_program.with_minimal_opt().emulator(n_qubits=1, debug_mode=True)
    assert dict(debug.run(value=2).results[0].entries)["value"] == 2
    try:
        debug.run(value=-1)
    except EmulatorError as exc:
        assert "value must be nonnegative" in str(exc)
        assert "require_nonnegative" in str(exc), str(exc)
        print("Expected panic with Guppy stack trace verified")
    else:
        raise AssertionError("Negative value must panic")
