"""QEC-cycle insertion policies, state-factory configuration and Nexus annotation.

Shows how `QECPolicy` (Reichardt-, Steane-, or Knill-style syndrome extraction with
per-gate costs) and `RUSStateFactoryConf` change the physical program, how `n_blocks`
caps data + QEC ancilla + factory blocks in guppyft 0.7+, how to bisect the minimum
`n_qubits`, and how `annotate` / `instance_from_params` round-trip HUGR metadata for
Quantinuum Nexus.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

import json

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std import quantum as qlib
from guppylang.std.platform import output
from selene_sim.backends.bundled_simulators import Coinflip, Stim
from selene_sim.event_hooks.instruction_log import CircuitExtractor

from guppyft.code.steane.encode import (
    QECPolicy,
    QECStyle,
    RUSStateFactoryConf,
    SteaneBuilder,
)


@guppy
def my_program() -> None:
    q0 = qlib.qubit()
    q1 = qlib.qubit()
    # Per-block cost counters with costs h=cx=1, threshold=2:
    qlib.h(q0)  #       [1, 0]
    qlib.cx(q0, q1)  #  [2, 1] -> QEC cycle on q0 -> [0, 1]
    qlib.h(q1)  #       [0, 2] -> QEC cycle on q1 -> [0, 0]
    output("q0", qlib.measure(q0).read())
    output("q1", qlib.measure(q1).read())


def n_measurements(pkg, n_qubits: int) -> int:
    logger = CircuitExtractor()
    (
        EmulatorBuilder()
        .build(pkg, n_qubits=n_qubits)
        .with_simulator(Stim(random_seed=42))
        .with_event_hook(logger)
        .run()
    )
    circ = logger.shots[0].get_user_circuit()
    return sum(1 for cmd in circ.get_commands() if "Measure" in str(cmd))


def min_n_qubits(pkg, hi: int = 64) -> int:
    """Bisect the smallest `n_qubits` that runs without a qubit-allocation panic.

    Coinflip(bias=0.0) forces every measurement to 0, so all repeat-until-success
    preparations succeed at the first attempt and no quantum state is simulated.
    """
    base = EmulatorBuilder().build(pkg, n_qubits=hi).with_simulator(Coinflip(bias=0.0))

    def runs(n: int) -> bool:
        try:
            res = base.with_n_qubits(n).run().collated_shots()
        except Exception as err:  # EmulatorError: "No more qubits available to allocate"
            if "No more qubits" in str(err):
                return False
            raise
        # A logical-block or factory shortage ends the shot with an `exit(...)` entry.
        return not any(key.startswith("exit") for key in res[0])

    lo, hi_ok = 0, hi
    if not runs(hi_ok):
        raise RuntimeError(f"program does not run with {hi} qubits")
    while hi_ok - lo > 1:
        mid = (lo + hi_ok) // 2
        if runs(mid):
            hi_ok = mid
        else:
            lo = mid
    return hi_ok


def main() -> None:
    reichardt_policy = QECPolicy(style=QECStyle.Reichardt, threshold=2)
    reichardt_policy.costs.h = 1.0
    reichardt_policy.costs.cx = 1.0

    steane_policy = QECPolicy(style=QECStyle.Steane, threshold=2)
    steane_policy.costs.h = 1.0
    steane_policy.costs.cx = 1.0

    knill_policy = QECPolicy(style=QECStyle.Knill, threshold=2)
    knill_policy.costs.h = 1.0
    knill_policy.costs.cx = 1.0

    # n_blocks covers live data qubits + QEC ancilla blocks (+0 Reichardt, +1 Steane, +2 Knill).
    archs = {
        # Default QECPolicy has all costs 0 -> no QEC cycles are ever inserted.
        "default": SteaneBuilder.new(n_blocks=2).build(),
        "reichardt-style QEC": (
            SteaneBuilder.new(n_blocks=2).with_qec_policy(reichardt_policy).build()
        ),
        "steane-style QEC": (
            SteaneBuilder.new(n_blocks=3).with_qec_policy(steane_policy).build()
        ),
        "knill-style QEC + zero factory(2)": (
            SteaneBuilder.new(n_blocks=4)
            .with_qec_policy(knill_policy)
            .with_zero_factory_conf(RUSStateFactoryConf(size=2, max_attempts=5))
            .build()
        ),
    }

    for name, arch in archs.items():
        pkg = arch.encode(my_program.compile())
        n_min = min_n_qubits(pkg)
        print(f"{name:36s} min n_qubits={n_min:3d}  measurements={n_measurements(pkg, n_min)}")

    # `build()` deep-copies the options: annotate reports the configuration at build time.
    arch = archs["knill-style QEC + zero factory(2)"]
    pkg = my_program.compile()
    arch.annotate(pkg)  # writes "qnt.nexus.compilation" metadata on the module root
    hugr = pkg.modules[0]
    meta = hugr[hugr.module_root].metadata["qnt.nexus.compilation"]
    print(json.dumps(meta["ft_encoding"]["params"]["qec_policy"], indent=1)[:200], "...")
    assert meta["ft_encoding"]["name"] == "steane"
    assert meta["ft_encoding"]["params"]["zero_factory"] == {"size": 2, "max_attempts": 5}

    # Reconstruct an equivalent SteaneInstance directly from annotated params.
    rebuilt = SteaneBuilder.instance_from_params(meta["ft_encoding"]["params"])
    assert rebuilt == arch

    try:
        knill_policy.costs.not_a_gate = 1.0  # type: ignore[attr-defined]
    except KeyError as err:
        print("unknown cost key rejected:", type(err).__name__)


if __name__ == "__main__":
    main()
