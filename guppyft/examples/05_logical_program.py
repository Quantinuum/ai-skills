"""Writing programs directly at the logical level (Steane and C4-Helix).

1. A custom T gadget (extra QEC cycles before injection) written with
   `guppyft.code.steane.logical`, lowered with `SteaneInstance.implement_ops`.
2. Logical teleportation lowered with two Steane architecture instances (default vs.
   Knill QEC policy + parallel zero factory) and their two-qubit depths compared.
3. A 2-logical-qubit block operations example written against
   `guppyft.code.helix.logical` and compiled to a logical HUGR package.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std.platform import output
from selene_sim.backends.bundled_simulators import Stim
from selene_sim.event_hooks.instruction_log import CircuitExtractor

import guppyft.code.helix.logical as hl
import guppyft.code.steane.logical as sl
from guppyft.code.steane.encode import (
    QECPolicy,
    QECStyle,
    RUSStateFactoryConf,
    SteaneBuilder,
)


@guppy
def custom_t(q: sl.Qubit) -> None:
    magic = sl.prep_t_state()  # consumes a logical block until injected
    sl.qec_cycle(magic)
    sl.qec_cycle(q)
    sl.inject_t(q, magic)  # takes ownership of `magic`


@guppy
def custom_t_example() -> None:
    q = sl.Qubit()  # logical |0>
    sl.h(q)
    for _ in range(4):  # T^4 = Z
        custom_t(q)
    sl.h(q)
    output("result", sl.measure_z(q).decode())  # expected: 1


@guppy
def steane_teleport() -> None:
    src = sl.Qubit()
    sl.x(src)
    tmp = sl.Qubit()
    tgt = sl.Qubit()
    sl.h(tmp)
    sl.cx(tmp, tgt)
    sl.cx(src, tmp)
    sl.h(src)
    if sl.measure_z(src).decode():
        sl.z(tgt)
    if sl.measure_z(tmp).decode():
        sl.x(tgt)
    output("tgt", sl.measure_z(tgt).decode())


@guppy
def helix_block_ops() -> None:
    # A C4-Helix Block holds two logical qubits (indices 0 and 1), initialized to |00>_L.
    # Exercise indexed 1q ops, intra-block 2q CX (0 -> 1), block-wide H, QEC, and readout:
    # |00>_L --X(0)--> |10>_L --CX--> |11>_L --H_all--> |-->_L.
    blk = hl.prep_zero()
    hl.x(blk, 0)
    hl.cx(blk)
    hl.h_all(blk)
    hl.qec_cycle(blk)
    m0, m1 = hl.measure_x_all(blk).decode()
    output("m0", m0)
    output("m1", m1)


def two_qubit_depth(pkg, n_qubits: int) -> int:
    logger = CircuitExtractor()
    (
        EmulatorBuilder()
        .build(pkg, n_qubits=n_qubits)
        .with_simulator(Stim(random_seed=42))
        .with_event_hook(logger)
        .run()
    )
    return logger.shots[0].get_user_circuit().depth_2q()


def main() -> None:
    # 1. Logical program with T gates -> statevector simulation (magic states).
    # Default QECStyle.Steane needs +1 ancilla block during `sl.qec_cycle`, so
    # 1 data + 1 magic + 1 Steane QEC ancilla = n_blocks=3 (22 physical qubits).
    steane = SteaneBuilder.new(n_blocks=3).build()
    physical = steane.implement_ops(custom_t_example.compile())  # logical -> physical
    res = (
        EmulatorBuilder()
        .build(physical, n_qubits=22)
        .statevector_sim()
        .with_seed(1)
        .with_shots(3)
        .run()
        .collated_counts()
    )
    print("custom T example:", res)
    assert res == {(("result", "1"),): 3}

    # 2. Same logical program, two architecture instances.
    policy = QECPolicy(style=QECStyle.Knill, threshold=2)
    policy.costs.h = 1.0
    policy.costs.cx = 1.0
    configured = (
        SteaneBuilder.new(n_blocks=5)  # 3 data blocks + 2 Knill QEC ancilla blocks
        .with_qec_policy(policy)
        .with_zero_factory_conf(RUSStateFactoryConf(size=2, max_attempts=5))
        .build()
    )
    default = SteaneBuilder.new(n_blocks=3).build()
    d0 = two_qubit_depth(default.implement_ops(steane_teleport.compile()), 22)
    d1 = two_qubit_depth(configured.implement_ops(steane_teleport.compile()), 36)
    print(f"two-qubit depth: default={d0}, Knill QEC + factory(2)={d1}")
    assert d1 > d0

    # 3. C4-Helix logical block operations HUGR compilation (2 logical qubits per Block).
    helix_pkg = helix_block_ops.compile()
    ext_names = {ext.name for ext in helix_pkg.extensions}
    helix_ops = {
        data.op.name()
        for mod in helix_pkg.modules
        for _, data in mod.nodes()
        if data.op.name().startswith("guppyft.helix.ops.")
    }
    print("Helix logical extensions:", sorted(ext_names))
    print("Helix logical ops:", sorted(helix_ops))
    assert {"guppyft.helix.ops", "guppyft.helix.types"} <= ext_names
    assert helix_ops == {
        "guppyft.helix.ops.prep_zero",
        "guppyft.helix.ops.x",
        "guppyft.helix.ops.cx",
        "guppyft.helix.ops.h_all",
        "guppyft.helix.ops.qec_cycle",
        "guppyft.helix.ops.measure_x_all",
    }


if __name__ == "__main__":
    main()
