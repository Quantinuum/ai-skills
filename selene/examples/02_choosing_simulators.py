"""Choosing a simulator: Quest (statevector), Stim (stabilizer), Coinflip.

- Quest: exact, any gate, memory 2^(n+4) bytes per process (~20 often practical).
- Stim: Clifford-only, thousands of qubits (memory O(n^2)).
- Coinflip: no quantum state at all -- syntax checking / cost estimation.

Requires: pip install -r selene/requirements.txt
"""

from guppylang import guppy
from guppylang.std.builtins import array, comptime, output
from guppylang.std.quantum import collect_measurements, cx, h, measure_array, qubit

N = 10  # GHZ width; Clifford-only, so every simulator below can run it


@guppy
def ghz() -> None:
    qs = array(qubit() for _ in range(comptime(N)))
    h(qs[0])
    for i in range(comptime(N) - 1):
        cx(qs[i], qs[i + 1])
    output("m", collect_measurements(measure_array(qs)))


from hugr.qsystem.result import QsysResult
from selene_sim import Coinflip, Quest, Stim, build

runner = build(ghz.compile())

# Statevector: exact amplitudes, general gate set
quest = QsysResult(runner.run_shots(Quest(), n_qubits=N, n_shots=100, random_seed=1))
print("Quest   :", quest.collated_counts())

# Stabilizer: Clifford circuits scale to thousands of qubits.
# angle_threshold tunes how strictly rotation angles must match Clifford values.
stim = QsysResult(runner.run_shots(Stim(random_seed=5), n_qubits=N, n_shots=100))
print("Stim    :", stim.collated_counts())

# Coinflip: measurements are biased coin tosses; use to smoke-test control flow
# and estimate cost without simulating quantum state.
coin = QsysResult(
    runner.run_shots(Coinflip(bias=0.5), n_qubits=N, n_shots=10, random_seed=249)
)
print("Coinflip:", coin.collated_counts())
