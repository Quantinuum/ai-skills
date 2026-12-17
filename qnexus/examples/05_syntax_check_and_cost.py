"""Validate a circuit on a free syntax checker and estimate its HQC cost.

The *SC devices accept a job, validate the program against the real
machine's constraints, and complete without running anything — the
recommended smoke test before any billable submission.
"""

from datetime import datetime

import qnexus as qnx
from pytket import Circuit

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

circuit = Circuit(2).H(0).CX(0, 1).measure_all()
ref = qnx.circuits.upload(circuit=circuit, name="bell-check")

# --- Syntax check on H2-1SC (free) ---------------------------------------
job = qnx.start_execute_job(
    programs=[ref],
    n_shots=[100],
    backend_config=qnx.QuantinuumConfig(device_name="H2-1SC"),
    name=f"bell-sc-{datetime.now():%Y%m%d-%H%M%S}",
)
status = qnx.jobs.wait_for(job)  # raises JobError if the program is invalid
print(f"Syntax check: {status.status.name}")  # COMPLETED == valid; no counts returned

# --- HQC cost estimate for the paid emulator/hardware --------------------
# Estimation runs via the syntax checker: free, and safe to call anytime.
hqc = qnx.circuits.cost(
    circuit_ref=ref,
    n_shots=1000,
    backend_config=qnx.QuantinuumConfig(device_name="H2-1E"),
    syntax_checker="H2-1SC",
)
print(f"Estimated cost on H2-1E for 1000 shots: {hqc} HQC")

# A real submission to H2-1E / H2-1 would reuse this call with the billable
# device_name plus a guard, e.g.:
#   qnx.start_execute_job(..., backend_config=qnx.QuantinuumConfig(
#       device_name="H2-1E"), max_cost=round(hqc * 1.2, 2))
# Only do that with the user's explicit approval.
