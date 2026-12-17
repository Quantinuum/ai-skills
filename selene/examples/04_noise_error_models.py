"""Adding noise: DepolarizingErrorModel and SimpleLeakageErrorModel.

Error models are plugins passed via error_model=; the program and simulator
stay unchanged, so ideal vs noisy comparisons are one-keyword swaps.

Requires: pip install -r selene/requirements.txt
"""

from guppylang import guppy
from guppylang.std.builtins import array, comptime, output
from guppylang.std.quantum import collect_measurements, cx, h, measure_array, qubit

N = 4


@guppy
def ghz() -> None:
    qs = array(qubit() for _ in range(comptime(N)))
    h(qs[0])
    for i in range(comptime(N) - 1):
        cx(qs[i], qs[i + 1])
    output("m", collect_measurements(measure_array(qs)))


from hugr.qsystem.result import QsysResult
from selene_sim import (
    DepolarizingErrorModel,
    Quest,
    SimpleLeakageErrorModel,
    build,
)

runner = build(ghz.compile())

# Ideal run (error_model omitted -> IdealErrorModel())
ideal = QsysResult(runner.run_shots(Quest(), n_qubits=N, n_shots=200, random_seed=1))
print("ideal      :", ideal.collated_counts())

# Depolarizing noise; probabilities per operation class, all in [0, 1]
noisy = QsysResult(
    runner.run_shots(
        Quest(),
        n_qubits=N,
        n_shots=200,
        random_seed=1,
        error_model=DepolarizingErrorModel(
            random_seed=123141,
            p_1q=1e-3,   # after each 1-qubit gate
            p_2q=1e-2,   # after each 2-qubit gate
            p_meas=1e-2, # measurement flip
            p_init=1e-3, # initialization error
        ),
    )
)
print("depolarizing:", noisy.collated_counts())

# Simplified leakage: gates leak qubits with p_leak; a leaked qubit in a
# 2-qubit gate leaks its partner. leak_measurement_bias biases leaked readout.
leaky = QsysResult(
    runner.run_shots(
        Quest(),
        n_qubits=N,
        n_shots=200,
        random_seed=1,
        error_model=SimpleLeakageErrorModel(
            random_seed=123141,
            p_leak=0.05,
            leak_measurement_bias=0.6,
        ),
    )
)
print("leakage     :", leaky.collated_counts())
