"""Dynamic allocation, mid-circuit measurement, logical qubit reuse and T gates.

Encodes programs with measurement-dependent control flow and qubit reuse (Clifford, run
with Stim), then a T-gate program whose physical magic-state preparation is
non-Clifford and must run on the statevector simulator. Finally shows what happens when
`n_blocks` is too small.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

import math

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std import quantum as qlib
from guppylang.std.builtins import array, owned
from guppylang.std.platform import output
from selene_sim.backends.bundled_simulators import Stim

from guppyft.code.steane.encode import SteaneBuilder


@guppy
def dynamic_allocation() -> None:
    q0 = qlib.qubit()
    qlib.h(q0)
    if qlib.measure(q0).read():  # allocate one or two logical qubits at runtime
        q_arr = array(qlib.qubit())
        for q in q_arr:
            output("q", qlib.measure(q).read())
    else:
        q_arr2 = array(qlib.qubit(), qlib.qubit())
        qlib.x(q_arr2[0])
        qlib.cx(q_arr2[0], q_arr2[1])
        for q in q_arr2:
            output("q", qlib.measure(q).read())


@guppy
def teleport_primitive(src: qlib.qubit @ owned) -> qlib.qubit:
    tmp = qlib.qubit()
    tgt = qlib.qubit()
    qlib.h(tmp)
    qlib.cx(tmp, tgt)
    qlib.cx(src, tmp)
    qlib.h(src)
    if qlib.measure(src).read():
        qlib.z(tgt)
    if qlib.measure(tmp).read():
        qlib.x(tgt)
    return tgt


@guppy
def qubit_reuse() -> None:
    # Five logical qubits are created in total, but at most three are alive at once.
    src = qlib.qubit()
    qlib.x(src)
    tgt = teleport_primitive(src)
    src = teleport_primitive(tgt)
    output("src", qlib.measure(src).read())


@guppy
def t_program() -> None:
    q = qlib.qubit()
    qlib.h(q)
    qlib.t(q)  # encoded via fault-tolerant magic-state preparation + injection
    qlib.h(q)
    output("m", qlib.measure(q).read())


def main() -> None:
    steane3 = SteaneBuilder.new(n_blocks=3).build()

    shots = (
        steane3.emulator(dynamic_allocation.compile(), n_qubits=22)
        .with_simulator(Stim(random_seed=3))
        .with_shots(40)
        .run()
        .collated_shots()
    )
    branches = {tuple(s["q"]) for s in shots}
    print("dynamic allocation outcomes:", branches)
    assert branches <= {(0,), (1, 1)} and len(branches) == 2

    reuse = (
        steane3.emulator(qubit_reuse.compile(), n_qubits=22)
        .with_simulator(Stim(random_seed=4))
        .with_shots(20)
        .run()
        .collated_counts()
    )
    print("double teleport with n_blocks=3:", reuse)
    assert reuse == {(("src", "1"),): 20}

    # T gates need one extra logical block (magic state) beyond the data qubits, and
    # Stim cannot run them: physical magic-state preparation uses non-Clifford rotations.
    steane2 = SteaneBuilder.new(n_blocks=2).build()
    t_counts = (
        steane2.emulator(t_program.compile(), n_qubits=17)
        .statevector_sim()
        .with_seed(5)
        .with_shots(300)
        .run()
        .collated_counts()
    )
    p1 = t_counts.get((("m", "1"),), 0) / 300
    print(f"P(1) after H T H: {p1:.3f} (exact sin^2(pi/8) = {math.sin(math.pi / 8) ** 2:.3f})")
    assert 0.07 < p1 < 0.23

    # Too few logical blocks is a *runtime* failure: the shot ends with an exit entry.
    steane1 = SteaneBuilder.new(n_blocks=1).build()
    res = (
        steane1.emulator(t_program.compile(), n_qubits=17)
        .statevector_sim()
        .with_shots(1)
        .run()
        .collated_shots()
    )
    print("n_blocks=1 with a T gate:", res)
    assert any(k.startswith("exit") for k in res[0])


if __name__ == "__main__":
    main()
