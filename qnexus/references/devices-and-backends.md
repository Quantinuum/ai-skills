# Devices, Backend Configs, Costs & Quotas

## Device tiers (cost model)

| Target | Config | Examples | Billing | Use for |
|---|---|---|---|---|
| H2 / Reimei hardware | `QuantinuumConfig` | `H2-1`, `H2-2`, `Reimei-1` | **HQC quota — real money** | Final runs only, with explicit user confirmation |
| Helios hardware | `HeliosConfig` | `Helios-1` | **HQC quota — real money** | Final runs only, with explicit user confirmation |
| H2 / Reimei hosted emulator | `QuantinuumConfig` | `H2-1E`, `H2-2E`, `Reimei-1E` | HQC-equivalent quota | H2 / Reimei noise emulation |
| Helios hosted emulator | `HeliosConfig` | `Helios-1E` | HQC-equivalent quota | Helios noise emulation |
| Syntax checker | matching generation config | `H2-1SC`, `H2-2SC`, `Reimei-1SC`, `Helios-1SC` | Free | Validate programs, cost estimation |
| Nexus-hosted lite emulator | `QuantinuumConfig` / `HeliosConfig` | `H2-1LE`, `H2-Emulator`, `Helios-1E-lite` | Simulation quota | Noisy simulation without HQCs |
| Nexus-hosted simulator | Qulacs, Aer(+State/Unitary), Selene | service-managed | Simulation quota | Development & testing |

Agent guidance: never submit to the first four tiers unless the user has
explicitly approved that specific submission; always pass `max_cost=` on
`qnx.execute(...)` / `qnx.start_execute_job(...)`. Prefer `*SC` or a hosted
simulator for iteration.

## Listing devices

```python
from qnexus.models import IssuerEnum
qnx.devices.get_all(issuers=[IssuerEnum.QUANTINUUM]).df()   # device_name & state columns (H2, Reimei, Helios)
qnx.devices.get_all(nexus_hosted=True).df()
qnx.devices.status(qnx.QuantinuumConfig(device_name="H2-1"))  # QuantinuumConfig (H2 / Reimei) only; for Helios inspect get_all().df()
```

Issuers: `QUANTINUUM, QISKIT (Aer), QULACS`.

## Backend configs

All importable as `qnx.<Name>` (defined in `quantinuum_schemas`); pass as
`backend_config=` to compile/execute. The config (not the function) decides
where a job runs. `QuantinuumConfig` covers H2 and Reimei targets (`H2-*`,
`Reimei-*`). Every Helios-generation QPU, emulator, and syntax checker must use
`HeliosConfig` (passing a `Helios-*` name to `QuantinuumConfig` is deprecated).

### QuantinuumConfig — H2 and Reimei hardware, emulators, checkers

```python
qnx.QuantinuumConfig(
    device_name="H2-1SC",        # REQUIRED: exact device string, mind the suffix!
    simulator="state-vector",    # emulators: "state-vector" (default) or "stabilizer"
    attempt_batching=False,
    max_batch_cost=None,         # total HQC cap across a batch (when attempt_batching=True)
    noisy_simulation=True,       # emulators: apply device noise model
    error_params=...,            # custom noise — see "Custom noise models" below
    compiler_options=...,        # QuantinuumCompilerOptions (or dict)
    leakage_detection=False, simplify_initial=False, no_opt=True,
)
```

Note: per-program `max_cost=` was removed from `QuantinuumConfig` and
`HeliosConfig` (`UnknownFieldWarning`, ignored if passed); pass `max_cost=` to
`qnx.execute(...)` or `qnx.start_execute_job(...)`.

### Hosted simulators (free tier)

```python
qnx.QulacsConfig(result_type="state_vector", gpu_sim=False, seed=None)
     # statevector sim; supports shots/counts/state
qnx.AerConfig(n_qubits=40, noise_model=None, seed=None)     # Qiskit Aer QASM sim
qnx.AerStateConfig(n_qubits=40)                             # statevector
qnx.AerUnitaryConfig(n_qubits=40)                           # unitary
```

Aer noise models: build `AerNoiseModel` from a qiskit `NoiseModel` dict
(requires `qnexus[qiskit]`).

### Selene hosted simulators

```python
from qnexus.models import (
    ClassicalReplaySimulator, CoinflipSimulator, MatrixProductStateSimulator,
    StabilizerSimulator, StatevectorSimulator, SimpleRuntime, HeliosRuntime,
)

qnx.SeleneConfig(simulator=StatevectorSimulator(), runtime=SimpleRuntime())
qnx.SelenePlusConfig(simulator=MatrixProductStateSimulator(chi=64), runtime=HeliosRuntime())
```

Pass `n_qubits=` on `qnx.execute(..., n_qubits=[10])` or
`qnx.start_execute_job(..., n_qubits=10)` — `n_qubits` is no longer accepted on
`SeleneConfig` / `SelenePlusConfig` (`UnknownFieldWarning`).

### HeliosConfig — all Helios-generation systems

```python
from quantinuum_schemas.models.backend_config import QuantinuumOptions

qnx.HeliosConfig(
    system_name="Helios-1",     # "Helios-1", "Helios-1E", "Helios-1E-lite", "Helios-1SC"
    emulator_config=None,       # HeliosEmulatorConfig for *E / *E-lite targets
    attempt_batching=False,
    max_batch_cost=None,        # batch HQC cap; pass per-program max_cost= on start_execute_job
    options=QuantinuumOptions(),  # optional system/compiler flags (e.g. dynamical decoupling, leakage repump, or server-side Iceberg options)
)
```

Use `HeliosConfig` even when the Helios target is an emulator or syntax
checker. Do not use `QuantinuumConfig(device_name="Helios-...")`. For
server-side Iceberg fault-tolerant encoding in Nexus Console on Helios targets,
follow <https://docs.quantinuum.com/guppy/ft/examples/iceberg_encoding.html>.

### Capability checks

`qnx.devices.supports_shots(cfg)`, `supports_counts`, `supports_state`,
`supports_unitary`, `supports_density_matrix`, `supports_expectation` — probe
before choosing how to read results.

## Custom noise models

Two separate noise surfaces, matching the two program families. All model
classes import from `qnexus.models`. Runnable demo: examples/11.

### H2 emulators — `noisy_simulation` + `UserErrorParams`

Applies to H2 `*E`/`*LE` emulator targets of `QuantinuumConfig` (ignored by
`*SC`, irrelevant to hardware). By default emulators apply the
device-calibrated noise model; override per-parameter — unset fields keep the
calibrated values:

```python
from qnexus.models import UserErrorParams

cfg = qnx.QuantinuumConfig(
    device_name="H2-1E",             # billable (HQC-equivalent) — confirm first
    noisy_simulation=True,           # False = run the emulator noiselessly
    error_params=UserErrorParams(
        p1=1e-4, p2=1e-3,            # 1q/2q gate fault probabilities
        p_meas=(1e-3, 2e-3),         # float, or (flip-0, flip-1) tuple
        p_init=2e-4,
    ),
)
```

`UserErrorParams` field groups (all optional):

- **Physical rates**: `p1`, `p2`, `p_meas`, `p_init`, `p_crosstalk_meas`,
  `p_crosstalk_init`, `p1_emission_ratio`, `p2_emission_ratio`
- **Dephasing/memory**: `quadratic_dephasing_rate`, `linear_dephasing_rate`,
  `coherent_to_incoherent_factor`, and bools `coherent_dephasing`,
  `transport_dephasing`, `idle_dephasing`
- **Arbitrary-angle ZZ scaling**: `przz_a/b/c/d`, `przz_power`
- **Scale factors** (multiply the calibrated model — easiest way to ask
  "what if the machine were 10× better?", e.g. `scale=0.1`): `scale`,
  `p1_scale`, `p2_scale`, `meas_scale`, `init_scale`, `memory_scale`,
  `emission_scale`, `crosstalk_scale`, `leakage_scale`

Parameter semantics: Quantinuum Systems emulator user guide.

### Selene / Helios emulators — `error_model=`

For HUGR/QIR programs. `SeleneConfig` accepts:

```python
from qnexus.models import DepolarizingErrorModel, NoErrorModel

qnx.SeleneConfig()                         # NoErrorModel() — ideal (default)
qnx.SeleneConfig(error_model=DepolarizingErrorModel(
    p_1q=0.005, p_2q=0.02, p_meas=0.01, p_init=0.005, seed=7))
```

`SelenePlusConfig` additionally accepts realistic Quantinuum-system noise
(and **defaults to** `QSystemErrorModel(name="alpha")`, not to ideal):

```python
from qnexus.models import HeliosCustomErrorModel, HeliosErrorParams, QSystemErrorModel

qnx.SelenePlusConfig(error_model=QSystemErrorModel(name="alpha"))  # preset
qnx.SelenePlusConfig(error_model=HeliosCustomErrorModel(           # tunable
    error_params=HeliosErrorParams(p2=1e-3, p_meas_0=1e-3, p_meas_1=2e-3,
                                   memory_scale=0.5)))
```

`HeliosErrorParams` mirrors `UserErrorParams` (rates, `przz_*`, scale
factors) with Helios extras: split `p_meas_0`/`p_meas_1`, leakage/seepage
(`p_prep_leak_ratio`, `p1_seepage_prob`, `p2_seepage_prob`, `leak2depolar`),
`p2_idle`.

The Helios hosted emulator (`Helios-1E`, billable — pass `max_cost=` on
`start_execute_job`) and Nexus-hosted lite emulator (`Helios-1E-lite`,
simulation quota, which also allows `DepolarizingErrorModel`,
`ClassicalReplaySimulator`, and simulator/runtime/error seeds) take
`emulator_config`:

```python
from qnexus.models import HeliosEmulatorConfig

qnx.HeliosConfig(system_name="Helios-1E",
                 emulator_config=HeliosEmulatorConfig(
                     error_model=QSystemErrorModel(name="alpha")))
```

Qulacs has no noise support; for qiskit-style noise on pytket circuits use
`AerConfig(noise_model=...)`.

## Cost estimation (HQC)

```python
qnx.circuits.cost(circuit_ref=ref, n_shots=1000,
                  backend_config=qnx.QuantinuumConfig(device_name="H2-1E"),
                  syntax_checker="H2-1SC")   # H2-* only; for Reimei-1 circuits run Reimei-1SC and read qnx.jobs.cost(sc_job)
qnx.hugr.cost_confidence(programs=hugr_ref, n_shots=100, system_name="Helios-1", target_region="us")
qnx.qir.cost_confidence(programs=qir_ref, n_shots=100, system_name="Helios-1", target_region="us")  # also supports Reimei-1 / H2-*
qnx.jobs.cost(job)              # actual HQCs charged after completion
qnx.jobs.cost_confidence(job)   # (cost, confidence) pairs
# Note: qnx.hugr.cost(...) and qnx.qir.cost(...) emit DeprecationWarning in qnexus 0.52+; prefer *_confidence.
```

Estimation runs via the free syntax checker — safe to call anytime. HQC =
Quantinuum credit unit; the formula weights 1q/2q gates, measurements, and
shots.

## Quotas

```python
qnx.quotas.get_all().df()          # name, usage, quota
qnx.quotas.get("simulation")       # also: "compilation", "jupyterhub", "database_usage"
qnx.quotas.check_quota("simulation")   # bool
```

Simulation/compilation quotas recharge per plan; database_usage covers stored
circuits/results (delete old projects to reclaim). HQC balances for hardware
live in the Quantinuum account (shown in the web UI), not in these four.
