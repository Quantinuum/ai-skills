"""Run a guppy program through Nexus: compile to HUGR, upload, execute.

Requires: pip install -r qnexus/requirements.txt
Default target below is the free Helios-1SC syntax checker. The commented
SeleneConfig block runs a real simulation on the hosted Selene emulator
(simulation quota). HUGR programs only run on Selene/SelenePlus/Helios
backends - never Qulacs/Aer/H2.
"""

from datetime import datetime

import qnexus as qnx
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import cx, h, measure, qubit


@guppy
def bell() -> None:
    q1, q2 = qubit(), qubit()
    h(q1)
    cx(q1, q2)
    output("q1", measure(q1).read())
    output("q2", measure(q2).read())


project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

hugr_ref = qnx.hugr.upload(hugr_package=bell.compile(), name="bell-hugr")
print(f"Uploaded HUGR {hugr_ref.id}")

# --- Syntax check against Helios (free) ----------------------------------
# Also available: "Helios-1E-lite" (hosted lite emulator) and
# options=QuantinuumOptions(...) on HeliosConfig for hardware options.
job = qnx.start_execute_job(
    programs=[hugr_ref],
    n_shots=[100],
    backend_config=qnx.HeliosConfig(system_name="Helios-1SC"),
    name=f"bell-hugr-sc-{datetime.now():%Y%m%d-%H%M%S}",
)
status = qnx.jobs.wait_for(job)
print(f"Helios syntax check: {status.status.name}")

# --- HQC estimate for the real Helios-1 ----------------------------------
[(hqc, confidence)] = qnx.hugr.cost_confidence(
    programs=hugr_ref, n_shots=100, system_name="Helios-1"
)
print(f"Estimated cost on Helios-1 for 100 shots: {hqc} HQC (confidence={confidence})")

# --- Simulate on hosted Selene (simulation quota, no HQCs) ---------------
# job = qnx.start_execute_job(
#     programs=[hugr_ref],
#     n_shots=[100],
#     n_qubits=[2],
#     backend_config=qnx.SeleneConfig(),  # statevector, noiseless
#     name=f"bell-hugr-selene-{datetime.now():%Y%m%d-%H%M%S}",
# )
# qnx.jobs.wait_for(job)
# qsys_result = qnx.jobs.results(job)[0].download_result()  # QsysResult
# print(qsys_result.collated_counts())
