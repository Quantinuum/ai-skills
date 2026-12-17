from __future__ import annotations

from guppylang.library import GuppyLibrary, link_name
from guppylang.std.angles import angle
from guppylang.std.builtins import array, comptime, control, dagger, nat, output
from guppylang.std.lang import Copy
from guppylang.std.quantum import (
    collect_measurements,
    cx,
    h,
    measure,
    measure_array,
    qubit,
    rz,
    t,
    tdg,
    x,
)
from pytket.passes import KAKDecomposition
from tket.passes import PauliGraphResynthesis, PytketHugrPass

from guppylang import OptimizationLevel, guppy


@guppy
def double[T: Copy, n: nat](xs: array[T, n]) -> array[T, comptime(2 * n)]:  # type: ignore[valid-type]
    return array(xs[i // 2] for i in range(comptime(2 * n)))  # type: ignore[call-arg, arg-type, misc]


@guppy.comptime(unitary=True)
def ladder[n: nat](qs: array[qubit, n]) -> None:
    for q0, q1 in zip(qs[:-1], qs[1:]):  # type: ignore[call-overload, call-arg, arg-type]  # noqa: RUF007
        cx(q0, q1)


@guppy
def program(enabled: bool) -> None:
    output("doubled", double(array(2, 3)))
    c = qubit()
    qs = array(qubit() for _ in range(3))
    if enabled:
        x(c)
    x(qs[0])
    with control(c), dagger:  # type: ignore[attr-defined]
        ladder(qs)
    output("control", measure(c).read())
    for q in qs:
        output("bit", measure(q).read())


def test_generic_arithmetic_modifiers_and_runtime_arguments() -> None:
    emulator = program.emulator(n_qubits=4)
    inactive = emulator.run(enabled=False).results[0].entries
    active = emulator.run(enabled=True).results[0].entries
    assert inactive == [
        ("doubled", [2, 2, 3, 3]),
        ("control", 0),
        ("bit", 1),
        ("bit", 0),
        ("bit", 0),
    ]
    assert active == [
        ("doubled", [2, 2, 3, 3]),
        ("control", 1),
        ("bit", 1),
        ("bit", 1),
        ("bit", 0),
    ]


@guppy.comptime
def _unrolled_gadget(qs: array[qubit, 3]) -> None:
    for _ in range(2):
        cx(qs[0], qs[1])
        cx(qs[1], qs[2])
        rz(qs[2], angle(0.25))
        cx(qs[1], qs[2])
        cx(qs[0], qs[1])


@guppy
def _pgr_entrypoint() -> None:
    qs = array(qubit() for _ in range(3))
    h(qs[0])
    h(qs[1])
    h(qs[2])
    _unrolled_gadget(qs)
    output("m", collect_measurements(measure_array(qs)))


@guppy
@link_name("test.clifford_t_unitary")
def _clifford_t_unitary(q0: qubit, q1: qubit, q2: qubit) -> None:
    h(q2)
    t(q0)
    cx(q0, q1)
    tdg(q1)
    cx(q0, q1)
    t(q1)
    cx(q1, q2)
    t(q2)
    cx(q1, q2)
    h(q2)


@guppy.declare
@link_name("test.clifford_t_unitary")
def _clifford_t_unitary_decl(q0: qubit, q1: qubit, q2: qubit) -> None: ...


@guppy
def _clifford_t_linked_roundtrip() -> None:
    q0, q1, q2 = qubit(), qubit(), qubit()
    h(q0)
    h(q1)
    h(q2)
    _clifford_t_unitary_decl(q0, q1, q2)
    h(q2)
    cx(q1, q2)
    tdg(q2)
    cx(q1, q2)
    tdg(q1)
    cx(q0, q1)
    t(q1)
    cx(q0, q1)
    tdg(q0)
    h(q2)
    h(q0)
    h(q1)
    h(q2)
    output("bits", array(measure(q0).read(), measure(q1).read(), measure(q2).read()))


def test_pauli_graph_resynthesis_and_t_optimization() -> None:
    base = (
        _pgr_entrypoint.emulator(n_qubits=3)
        .coinflip_sim()
        .with_metrics()
        .run()
        .metrics()[0]["user_program"]
    )
    opt = (
        _pgr_entrypoint.with_opt_level(OptimizationLevel.Default)
        .with_optimization(PauliGraphResynthesis())
        .with_optimization(PytketHugrPass(KAKDecomposition()))
        .emulator(n_qubits=3)
        .coinflip_sim()
        .with_metrics()
        .run()
        .metrics()[0]["user_program"]
    )
    assert opt["rzz_count"] < base["rzz_count"]

    t_pkg = (
        _clifford_t_unitary.with_opt_level(OptimizationLevel.Default)
        .with_optimization(PauliGraphResynthesis(t_optimization=True, ancilla_budget=0))
        .compile_function()
    )
    assert len(t_pkg.to_bytes()) > 0

    lib = GuppyLibrary.from_members(_clifford_t_unitary)
    lib_pkg = lib.compile()
    res = PauliGraphResynthesis(t_optimization=True, ancilla_budget=0).run(
        lib_pkg.modules[0], inplace=True
    )
    assert res.modified
    shots = (
        _clifford_t_linked_roundtrip.emulator(n_qubits=3, libs=[lib_pkg])
        .with_seed(7)
        .with_shots(16)
        .run()
        .results
    )
    assert len(shots) == 16
    assert all(shot.entries == [("bits", [0, 0, 0])] for shot in shots)

