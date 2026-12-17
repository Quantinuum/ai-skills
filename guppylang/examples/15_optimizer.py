"""
Optimizer: choosing an optimization level and adding custom passes
===================================================================
Source: https://docs.quantinuum.com/guppy/api/optimizer.html

Demonstrates:
- OptimizationLevel.Default / .Classical / .Minimal and what each runs
- with_opt_level() and the with_minimal_opt() shorthand
- Measuring the actual effect on compiled HUGR size
- Chaining a custom TKET pass with with_optimization()
- Emulating through an OptimizerInstance
"""

import re
from collections import Counter

from guppylang import OptimizationLevel, guppy
from guppylang.std.angles import angle
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, cx, h, measure, measure_array, qubit, rz, t, tdg


# ── A program with something for each level to chew on ───────────────────────

@guppy
def main() -> None:
    """`h(q); h(q)` is a redundant self-inverse pair; the branch bodies are
    constant-foldable classical work."""
    q = qubit()
    h(q)
    h(q)
    if measure(q).read():
        output("result", 2 + 2)
    else:
        output("result", 3 + 3)


def package_stats(pkg) -> tuple[int, Counter]:
    """Serialize a compiled package and count the tket extensions it references."""
    blob = pkg._to_serial().model_dump_json()
    exts = re.findall(r'"(tket\.[a-zA-Z0-9_.]+)"', blob)
    return len(blob), Counter(exts)


if __name__ == "__main__":
    # ── What each level actually runs ────────────────────────────────────────
    print("Passes per level:")
    for level in OptimizationLevel:
        names = [type(p).__name__ for p in level.passes()]
        print(f"  {level.name:10s} {names}")

    # ── Compile at each level and compare ────────────────────────────────────
    # Default is what plain `main.compile()` uses.
    packages = [
        ("Default", main.compile()),
        ("Classical", main.with_opt_level(OptimizationLevel.Classical).compile()),
        ("Minimal", main.with_minimal_opt().compile()),
    ]

    print("\nCompiled HUGR size by level:")
    for name, pkg in packages:
        size, exts = package_stats(pkg)
        print(f"  {name:10s} {size:6d} chars   {dict(sorted(exts.items()))}")

    print(
        "\n  Minimal -> Classical: classical control flow simplified (Normalize)."
        "\n  Classical -> Default: RemoveRedundancies cancels the h; h pair."
        "\n  Classical keeps the self-inverse Hadamards by design — it is not"
        "\n  allowed to alter quantum operations."
    )

    # ── with_minimal_opt() is just a shorthand ───────────────────────────────
    a = len(main.with_minimal_opt().compile()._to_serial().model_dump_json())
    b = len(
        main.with_opt_level(OptimizationLevel.Minimal)
        .compile()
        ._to_serial()
        .model_dump_json()
    )
    print(f"\nwith_minimal_opt() == with_opt_level(Minimal): {a == b}")

    # ── Custom passes run after the level's passes, in the order added ───────
    from pytket.passes import KAKDecomposition
    from tket.passes import InlineFunctions, PauliGraphResynthesis, PytketHugrPass

    custom = main.with_minimal_opt().with_optimization(InlineFunctions()).compile()
    size, _ = package_stats(custom)
    print(f"\nMinimal + InlineFunctions(): {size} chars")

    # ── PauliGraphResynthesis + PytketHugrPass on comptime-unrolled regions ──
    @guppy.comptime
    def unrolled_gadget(qs: array[qubit, 3]) -> None:
        for _ in range(2):
            cx(qs[0], qs[1])
            cx(qs[1], qs[2])
            rz(qs[2], angle(0.25))
            cx(qs[1], qs[2])
            cx(qs[0], qs[1])

    @guppy
    def pgr_main() -> None:
        qs = array(qubit() for _ in range(3))
        h(qs[0])
        h(qs[1])
        h(qs[2])
        unrolled_gadget(qs)
        output("m", collect_measurements(measure_array(qs)))

    base_metrics = (
        pgr_main.emulator(n_qubits=3).coinflip_sim().with_metrics().run().metrics()[0]["user_program"]
    )
    pgr_metrics = (
        pgr_main.with_opt_level(OptimizationLevel.Default)
        .with_optimization(PauliGraphResynthesis())
        .with_optimization(PytketHugrPass(KAKDecomposition()))
        .emulator(n_qubits=3)
        .coinflip_sim()
        .with_metrics()
        .run()
        .metrics()[0]["user_program"]
    )
    print(
        f"\nPauliGraphResynthesis + KAKDecomposition: "
        f"rzz_count {base_metrics['rzz_count']} -> {pgr_metrics['rzz_count']}"
    )
    assert pgr_metrics["rzz_count"] < base_metrics["rzz_count"]

    # ── TODD T-gate optimization on a unitary Clifford + T subroutine ────────
    @guppy
    def clifford_t_subroutine(q0: qubit, q1: qubit, q2: qubit) -> None:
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

    t_opt_pkg = (
        clifford_t_subroutine.with_opt_level(OptimizationLevel.Default)
        .with_optimization(PauliGraphResynthesis(t_optimization=True, ancilla_budget=0))
        .compile_function()
    )
    print(f"Unitary TODD T-opt compiled: {type(t_opt_pkg).__name__}")

    # ── compile_function() for non-entrypoint functions ──────────────────────
    fn_pkg = main.with_minimal_opt().compile_function()
    print(f"compile_function() at Minimal: {type(fn_pkg).__name__}")

    # ── Emulating through an OptimizerInstance ───────────────────────────────
    # Classical guarantees the emulator runs exactly the quantum operations in
    # the source — useful when you are debugging a gate sequence.
    sim = (
        main.with_opt_level(OptimizationLevel.Classical)
        .with_target_platform("helios")
        .emulator(n_qubits=1)
        .with_seed(11)
        .with_shots(200)
    )
    results = list(sim.run().results)
    counts = Counter(dict(r.entries)["result"] for r in results)
    print(f"\nEmulated at Classical, 200 shots -> result counts: {dict(counts)}")
    assert counts == {6: 200}
    print("  Verified: h;h leaves |0>, so every shot takes the else-branch.")
