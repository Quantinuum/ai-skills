# Selene Error Models (Noise)

An error model is an optional plugin sitting between the runtime and the
simulator: it injects and tracks noise per operation. Pass via
`error_model=` on `run`/`run_shots`. Because it is orthogonal to the program,
you can compare ideal vs noisy behaviour without touching code:

1. Validate algorithm logic ideally first,
2. re-run the same build with an error model,
3. progressively adopt hardware-informed models as they become available.

All error models accept `random_seed=<int>`.

## IdealErrorModel (default)

No noise. `run_shots` uses `IdealErrorModel()` when `error_model` is omitted.

## DepolarizingErrorModel

Depolarizing noise on each operation class. The complete parameter list is
`p_1q`, `p_2q`, `p_meas`, `p_init` (all probabilities in [0, 1], default 0.0)
plus `random_seed`:

```python
from selene_sim import DepolarizingErrorModel

error_model = DepolarizingErrorModel(
    random_seed=123141,
    p_1q=1e-5,    # after each 1-qubit gate
    p_2q=1.4e-4,  # after each 2-qubit gate
    p_meas=1e-3,  # measurement flip
    p_init=1e-5,  # initialization error
)
res = QsysResult(runner.run_shots(
    Stim(), n_qubits=4, n_shots=1000, error_model=error_model))
```

Pauli noise: works with both `Quest` and `Stim`.

## SimpleLeakageErrorModel

Simplified leakage: each gate leaks a qubit to an auxiliary state with
probability `p_leak`; in a 2-qubit gate, one leaked qubit leaks both.
`leak_measurement_bias` (in [0,1]) biases what a leaked qubit reads out as.

```python
from selene_sim import SimpleLeakageErrorModel

error_model = SimpleLeakageErrorModel(
    random_seed=123141,
    p_leak=0.1,
    leak_measurement_bias=0.6,
)
```

## Custom error models

Error models are plugins (`selene_core.ErrorModel`); build your own via the
extensibility API — example implementation in `selene-core/examples/error_model`
of the repo (https://github.com/Quantinuum/selene).
