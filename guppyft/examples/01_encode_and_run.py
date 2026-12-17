"""Push-button Steane encoding of a QEC-agnostic Guppy program.

Writes ordinary `guppylang.std.quantum` teleportation, checks it is encodable, encodes
it with the Steane [[7,1,3]] architecture, and runs it noiselessly with Stim, both via
an explicit `EmulatorBuilder` and via the `SteaneInstance.emulator()` shortcut.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std import quantum as qlib
from guppylang.std.builtins import owned
from guppylang.std.platform import output
from selene_sim.backends.bundled_simulators import Stim

from guppyft.code.steane.encode import SteaneBuilder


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
def teleport() -> None:
    src = qlib.qubit()
    qlib.x(src)  # teleport |1>
    tgt = teleport_primitive(src)
    output("tgt", qlib.measure(tgt).read())


def main() -> None:
    # n_blocks = total logical-block budget across live data, QEC ancillas, and factories.
    steane = SteaneBuilder.new(n_blocks=3).build()

    pkg = teleport.compile()  # computational HUGR package
    steane.check_may_encode(pkg)  # raises UncompilableError on unsupported ops
    encoded = steane.encode(pkg)  # computational -> logical -> physical

    # 3 Steane blocks x 7 data qubits + 1 flag qubit for zero-state preparation.
    shots = (
        EmulatorBuilder()
        .build(encoded, n_qubits=22)
        .with_simulator(Stim(random_seed=1))
        .with_shots(50)
        .run()
    )
    counts = shots.collated_counts()
    print("EmulatorBuilder counts:", counts)
    assert counts == {(("tgt", "1"),): 50}

    # Shortcut: encode + build the emulator in one call (takes the *unencoded* pkg).
    counts2 = (
        steane.emulator(teleport.compile(), n_qubits=22)
        .with_simulator(Stim(random_seed=2))
        .with_shots(10)
        .run()
        .collated_counts()
    )
    print("SteaneInstance.emulator counts:", counts2)
    assert counts2 == {(("tgt", "1"),): 10}


if __name__ == "__main__":
    main()
