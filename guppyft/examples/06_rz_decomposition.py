"""Arbitrary Rz rotations on Steane: comparator-based decomposition, then encoding.

Steane encoding only accepts Clifford+T. A raw `rz` raises `UncompilableError`, so
decompose first: `ComparatorRzDecomposer` (Rz -> Clifford + Toffoli + RUS) followed by
`ToffoliDecomposer` (Toffoli -> Clifford+T). The angle here is generated at runtime.

Resources: n_blocks = 1 (target) + 1 (magic-state workspace) + n_ancillas, where
n_ancillas = 2*ceil(log2(1/epsilon)). Coinflip(bias=0.0) forces every measurement to 0,
which selects the RUS success branches without simulating the state.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std.platform import output
from guppylang.std.qsystem.random import RNG
from guppylang.std.angles import angle
from guppylang.std.quantum import h, measure, qubit, rz
from selene_sim.backends.bundled_simulators import Coinflip
from selene_sim.event_hooks.instruction_log import CircuitExtractor

from guppyft.code.steane.encode import SteaneBuilder
from guppyft.decompose import ComparatorRzDecomposer, ToffoliDecomposer
from guppyft.encode import UncompilableError


@guppy
def random_rz() -> None:
    rng = RNG(123)
    theta = rng.random_angle()  # runtime angle
    rng.discard()

    target = qubit()
    h(target)
    rz(target, theta)
    rz(target, -theta)
    h(target)
    output("result", measure(target).read())  # ideally 0


@guppy
def single_rz() -> None:
    q = qubit()
    rz(q, angle(0.1))
    output("m", measure(q).read())


def main() -> None:
    # 1. Without decomposition, encoding fails on the Rz.
    #    (Default compile of `random_rz` may squash rz(t)rz(-t) away and hide this.)
    try:
        SteaneBuilder.new(n_blocks=2).build().check_may_encode(single_rz.compile())
        raise AssertionError("expected UncompilableError")
    except UncompilableError as e:
        print("without decomposition:", str(e).splitlines()[0])

    # 2. Decompose. Minimal optimisation stops the rz pair from being squashed away.
    pkg = random_rz.with_minimal_opt().compile()
    rz_decomposer = ComparatorRzDecomposer(epsilon=0.1, max_attempts=15)
    rz_decomposer.then(ToffoliDecomposer()).run(pkg.modules[0], inplace=True)
    n_anc = rz_decomposer.n_ancillas()
    print("comparator ancillas:", n_anc)  # 8 for epsilon=0.1

    logger = CircuitExtractor()
    (
        EmulatorBuilder()
        .build(pkg, n_qubits=1 + n_anc)
        .with_simulator(Coinflip(bias=0.0))
        .with_event_hook(logger)
        .run()
    )
    unencoded = logger.shots[0].get_user_circuit().depth_2q()

    # 3. Encode and emulate: one block per ancilla + target + magic workspace.
    n_blocks = 2 + n_anc
    steane = SteaneBuilder.new(n_blocks=n_blocks).build()
    steane.check_may_encode(pkg)  # passes now
    res = (
        steane.emulator(pkg, n_qubits=73)  # 7*10 + 3 flag ancillas (docs value)
        .with_simulator(Coinflip(bias=0.0))
        .with_event_hook(logger)
        .run()
    )
    encoded = logger.shots[1].get_user_circuit().depth_2q()
    print(f"two-qubit depth: unencoded={unencoded}, Steane-encoded={encoded}")
    print("result:", res.collated_counts())
    assert encoded > 10 * unencoded


if __name__ == "__main__":
    main()
