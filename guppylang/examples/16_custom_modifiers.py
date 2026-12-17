"""Guppy 1.1: custom modifier implementations, with coherent-control checks.

Run from the repository root: python guppylang/examples/16_custom_modifiers.py
Source: https://github.com/Quantinuum/guppylang/tree/guppylang-v1.1.1
"""

from guppylang import guppy
from guppylang.std.builtins import array, control, dagger, nat, output
from guppylang.std.quantum import (
    collect_measurements, h, measure, measure_array, qubit, s, sdg,
)


@guppy.unitary
class phase_loop:
    # No self and no @staticmethod: this class defines a callable gate.
    # Loops here cannot be automatically daggered. Supply the inverse explicitly.
    @guppy
    def __call__(q: qubit) -> None:
        for _ in range(3):
            s(q)

    @guppy
    def daggered(q: qubit) -> None:
        for _ in range(3):
            sdg(q)

    @guppy
    def controlled[n: nat](q: qubit, controls: array[qubit, n]) -> None:
        for _ in range(3):
            with control(controls):
                s(q)

    @guppy
    def ctrl_daggered[n: nat](q: qubit, controls: array[qubit, n]) -> None:
        for _ in range(3):
            with control(controls):
                sdg(q)


@guppy
def inverse_check() -> None:
    q = qubit()
    h(q)
    phase_loop(q)
    with dagger:
        phase_loop(q)
    h(q)
    output("restored", measure(q).read())


@guppy
def prepare_bell(c: qubit, q: qubit) -> None:
    h(c)
    h(q)
    # Two controlled S^3 calls give controlled-Z (S^6 = Z).
    # On |++>, then H on target, this creates a Bell pair.
    with control(c):
        phase_loop(q)
        phase_loop(q)
    h(q)


@guppy
def coherent_check() -> None:
    c, q = qubit(), qubit()
    prepare_bell(c, q)
    output("c", measure(c).read())
    output("q", measure(q).read())


@guppy
def coherent_x_check() -> None:
    c, q = qubit(), qubit()
    prepare_bell(c, q)
    # X-basis correlations distinguish the Bell state from a dephased
    # mixture of |00> and |11>, which also passes the Z-basis check.
    h(c)
    h(q)
    output("c", measure(c).read())
    output("q", measure(q).read())


@guppy
def combined_check() -> None:
    controls = array(qubit(), qubit())
    q = qubit()
    h(controls[0])
    h(controls[1])
    h(q)
    with control(controls):
        phase_loop(q)
    with control(controls), dagger:
        phase_loop(q)
    h(q)
    h(controls[0])
    h(controls[1])
    output("target", measure(q).read())
    output("controls", collect_measurements(measure_array(controls)))


if __name__ == "__main__":
    for name, program in (("inverse", inverse_check), ("coherent Z", coherent_check),
                          ("coherent X", coherent_x_check),
                          ("combined", combined_check)):
        program.check()
        program.with_minimal_opt().compile()
        shots = program.emulator(n_qubits=3).with_seed(12).with_shots(32).run()
        records = [dict(shot.entries) for shot in shots.results]
        assert len(records) == 32
        if program in (coherent_check, coherent_x_check):
            assert all(r["c"] == r["q"] for r in records)
        elif program is combined_check:
            assert all(r == {"target": 0, "controls": [0, 0]} for r in records)
        else:
            assert all(r == {"restored": 0} for r in records)
        print(f"{name}: 32 shots verified")
