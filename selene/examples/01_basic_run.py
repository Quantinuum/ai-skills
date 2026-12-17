"""Basic Selene usage: both ways to run a Guppy program.

1. Quick path: guppylang's built-in emulator builder (Selene under the hood).
2. Direct path: selene_sim.build + SeleneInstance.run_shots for full control.

Requires: pip install -r selene/requirements.txt
"""

from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, h, cx, measure


@guppy
def main() -> None:
    # Bell pair; guppylang v1: measure() is lazy -> .read() yields the bool
    q0, q1 = qubit(), qubit()
    h(q0)
    cx(q0, q1)
    output("a", measure(q0).read())
    output("b", measure(q1).read())


# --- 1. Quick path -----------------------------------------------------------
sim_result = main.emulator(n_qubits=2).with_seed(2).with_shots(5).run()
print("emulator builder:", list(sim_result.results))

# --- 2. Direct path ----------------------------------------------------------
from hugr.qsystem.result import QsysResult
from selene_sim import Quest, build

hugr = main.compile()  # guppy -> HUGR package
runner = build(hugr)   # HUGR -> compiled Selene instance

results = QsysResult(
    runner.run_shots(
        Quest(),          # statevector simulator (the default choice)
        n_qubits=2,
        n_shots=100,
        random_seed=7,    # reproducible: seeds simulator/error model/runtime
    )
)
print("collated counts:", results.collated_counts())
print("first shot entries:", results.results[0].entries)
