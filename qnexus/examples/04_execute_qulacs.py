"""Execute a circuit on the Nexus-hosted Qulacs simulator (free tier).

Uses the blocking qnx.execute utility: submit, wait, download in one call.
Qulacs consumes simulation quota, never HQCs.
"""

from datetime import datetime

import qnexus as qnx
from pytket import Circuit

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

circuit = Circuit(2).H(0).CX(0, 1).measure_all()
ref = qnx.circuits.upload(circuit=circuit, name="bell-qulacs")

# --- Shots / counts -------------------------------------------------------
results = qnx.execute(
    programs=[ref],
    n_shots=[1000],                      # list: one entry per program
    backend_config=qnx.QulacsConfig(),
    name=f"bell-qulacs-{datetime.now():%Y%m%d-%H%M%S}",
    timeout=300.0,
)
backend_result = results[0]              # pytket BackendResult
print("Counts:", dict(backend_result.get_counts()))

# --- Statevector (no measurements in the circuit for a clean state) ------
sv_ref = qnx.circuits.upload(circuit=Circuit(2).H(0).CX(0, 1), name="bell-state")
sv_results = qnx.execute(
    programs=[sv_ref],
    n_shots=[1],
    backend_config=qnx.QulacsConfig(result_type="state_vector"),
    name=f"bell-state-{datetime.now():%Y%m%d-%H%M%S}",
)
print("Statevector:", sv_results[0].get_state().round(3))
