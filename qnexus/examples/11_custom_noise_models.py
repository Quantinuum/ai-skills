"""Customise emulator noise: H2 emulators and Selene.

Two independent noise surfaces:
  A. H2 emulators (H2-1E/H2-2E): QuantinuumConfig(noisy_simulation=,
     error_params=UserErrorParams(...)) — overrides the device-calibrated
     model. Validated here on the free H2-1SC checker (E-targets are billable).
  B. Selene (HUGR programs): SeleneConfig(error_model=...) — NoErrorModel
     (default) vs DepolarizingErrorModel, demonstrated with real counts.
     SelenePlusConfig adds QSystemErrorModel / HeliosCustomErrorModel.

Requires: pip install -r qnexus/requirements.txt
"""

from datetime import datetime

import qnexus as qnx
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, cx, h, measure_array, qubit
from pytket import Circuit
from qnexus.models import DepolarizingErrorModel, UserErrorParams

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)
stamp = f"{datetime.now():%Y%m%d-%H%M%S}"

# ========================================================================
# Part A — H2 emulator noise via UserErrorParams
# ========================================================================
# Unset fields keep the device-calibrated value; set fields override it.
noisy_h2 = qnx.QuantinuumConfig(
    device_name="H2-1SC",            # free validation; "H2-1E" for the real run
    noisy_simulation=True,           # False = ideal (noiseless) emulator run
    error_params=UserErrorParams(
        p1=1e-4,                     # 1-qubit gate fault probability
        p2=1e-3,                     # 2-qubit gate fault probability
        p_meas=(1e-3, 2e-3),         # bit-flip prob (0-result, 1-result)
        p_init=2e-4,                 # init fault probability
        quadratic_dephasing_rate=0.1,
        scale=1.0,                   # or scale all rates: scale=0.1 → "10x better"
    ),
)

ref = qnx.circuits.upload(
    circuit=Circuit(2).H(0).CX(0, 1).measure_all(), name="noise-demo-bell"
)
job = qnx.start_execute_job(
    programs=[ref], n_shots=[100], backend_config=noisy_h2,
    name=f"noise-params-sc-{stamp}",
)
print(f"H2-1SC accepted error_params config: {qnx.jobs.wait_for(job).status.name}")
# Real noisy emulation: device_name="H2-1E" + max_cost= — billable
# (HQC-equivalent), needs the user's explicit approval.

# ========================================================================
# Part B — Selene error models (HUGR programs), ideal vs depolarizing
# ========================================================================
@guppy
def bell() -> None:
    qs = array(qubit() for _ in range(2))
    h(qs[0])
    cx(qs[0], qs[1])
    output("c", collect_measurements(measure_array(qs)))


hugr_ref = qnx.hugr.upload(hugr_package=bell.compile(), name="noise-demo-hugr")

for label, config in [
    ("ideal (NoErrorModel)", qnx.SeleneConfig()),
    ("depolarizing", qnx.SeleneConfig(
        error_model=DepolarizingErrorModel(
            p_1q=0.005, p_2q=0.02, p_meas=0.01, p_init=0.005, seed=7,
        ),
    )),
]:
    results = qnx.execute(
        programs=[hugr_ref], n_shots=[500], n_qubits=[2], backend_config=config,
        name=f"selene-{label.split()[0]}-{stamp}",
    )
    counts = results[0].collated_counts()   # blocking execute returns QsysResult
    print(f"Selene {label}: {dict(counts)}")
# Ideal shows only 00/11; depolarizing leaks 01/10 outcomes.

# SelenePlus / Helios-1E variants (see devices-and-backends.md):
#   qnx.SelenePlusConfig()                       # QSystemErrorModel("alpha") default
#   qnx.SelenePlusConfig(error_model=HeliosCustomErrorModel(
#       error_params=HeliosErrorParams(p2=1e-3, memory_scale=0.5)))
#   qnx.HeliosConfig(system_name="Helios-1E",    # billable! pass max_cost=5 on execute/start_execute_job
#       emulator_config=HeliosEmulatorConfig(error_model=QSystemErrorModel()))
