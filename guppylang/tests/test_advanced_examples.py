"""Test the runnable skill examples, rather than copies of their implementations."""

from importlib import import_module
from types import ModuleType

import pytest
from guppylang.emulator import EmulatorError
from guppylang.std.quantum import measure, qubit, reset
from guppylang_internals.error import GuppyError

from guppylang import guppy


@pytest.fixture(scope="module")
def data() -> ModuleType:
    return import_module("examples.19_data_and_ownership")


def test_reset_and_retained_measurement(data: ModuleType) -> None:
    assert data.reset_demo.emulator(n_qubits=1).run().results[0].entries == [
        ("after_reset", 0)
    ]
    assert data.retain_measurement_demo.emulator(n_qubits=1).run().results[
        0
    ].entries == [
        ("before_reset", 1),
        ("after_reset", 0),
    ]


def test_join_transfers_qubits_in_order(data: ModuleType) -> None:
    assert data.join_demo.emulator(n_qubits=3).run().results[0].entries == [
        ("bits", [0, 1, 1])
    ]


def test_join_handles_zero_sizes(data: ModuleType) -> None:
    assert data.join_edge_cases.emulator(n_qubits=1).run().results[0].entries == [
        ("left_empty", [0]),
        ("right_empty", [0]),
        ("both_empty", 1),
    ]


def test_alias_lookup_and_runtime_math(data: ModuleType) -> None:
    result = data.classical_demo.emulator(n_qubits=1).run(theta=0.456)
    outputs = result.results[0].as_dict()
    assert outputs["lookup"] == 2
    assert outputs["total"] == pytest.approx(1.0)
    assert outputs["trig_norm"] == pytest.approx(1.0)
    assert outputs["rounded"] == pytest.approx(0.46)


def test_struct_borrowing_and_frozen_copying(data: ModuleType) -> None:
    assert data.data_demo.emulator(n_qubits=1).run().results[0].entries == [
        ("borrowed", 4),
        ("frozen", 6),
    ]
    data.make_request.compile_function()


def test_mutable_scalar_struct_cannot_be_copied() -> None:
    @guppy.struct
    class Counter:
        value: int

    @guppy
    def bad_copy() -> int:
        first = Counter(1)  # type: ignore[call-arg]  # Guppy struct constructor
        second = first
        first.value = 2
        return second.value

    with pytest.raises(GuppyError, match="Copy violation"):
        bad_copy.check()


def test_reset_cannot_recover_a_consumed_qubit() -> None:
    @guppy
    def bad_reset() -> None:
        q = qubit()
        measure(q).read()
        reset(q)

    with pytest.raises(GuppyError, match="Copy violation"):
        bad_reset.check()


def test_library_declaration_links_by_name() -> None:
    module = import_module("examples.20_library_linking")
    package = module.library.compile()
    emulator = module.consumer.emulator(n_qubits=1, libs=[package])
    assert emulator.run(value=41).results[0].entries == [("answer", 42)]
    assert emulator.run(value=-1).results[0].entries == [("answer", 0)]


@pytest.mark.parametrize("inverse", [False, True])
def test_custom_control_matches_automatic_synthesis(inverse: bool) -> None:
    module = import_module("examples.21_custom_modifiers")
    result = (
        module.compare.emulator(n_qubits=3)
        .with_seed(7)
        .with_shots(24)
        .run(inverse=inverse)
    )
    assert len(result.results) == 24
    assert all(shot.entries == [("bits", [0, 0, 0])] for shot in result.results)


def test_custom_dagger_is_an_inverse() -> None:
    module = import_module("examples.21_custom_modifiers")
    result = module.inverse_demo.emulator(n_qubits=2).with_shots(8).run()
    assert all(shot.entries == [("bits", [0, 0])] for shot in result.results)


def test_analysis_is_collected_per_runtime_branch() -> None:
    module = import_module("examples.22_emulator_analysis")
    emulator = module.conditional.emulator(n_qubits=1).with_trace().with_metrics()
    result = emulator.run_per_shot([{"enabled": False}, {"enabled": True}])
    assert [shot.entries for shot in result.results] == [[("bit", 0)], [("bit", 1)]]
    assert len(result.traces()) == len(result.metrics()) == len(result.circuits()) == 2
    assert result.circuits()[0].get_commands() != result.circuits()[1].get_commands()


def test_debug_panic_reports_failure() -> None:
    module = import_module("examples.22_emulator_analysis")
    emulator = module.require_positive.with_minimal_opt().emulator(
        n_qubits=1, debug_mode=True
    )
    with pytest.raises(EmulatorError, match="value must be positive"):
        emulator.run(value=0)
