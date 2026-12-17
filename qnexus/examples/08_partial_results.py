"""Retrieve partial results from a job that is still executing.

qnx.jobs.results(job, allow_incomplete=True) returns a mixed list:
ExecutionResultRef for items that already have results, IncompleteJobItemRef
for items with nothing to download yet. On backends that stream shots
(Quantinuum systems running HUGR/QIR -> Qsys results) a RUNNING item can
already expose partial shots; pytket-result backends complete item by item.
"""

import time
from datetime import datetime

import qnexus as qnx
from pytket import Circuit
from qnexus.models.references import ExecutionResultRef

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

# A batch of three programs — items complete individually.
refs = [
    qnx.circuits.upload(
        circuit=Circuit(n).H(0).measure_all(), name=f"partial-demo-{n}q"
    )
    for n in (2, 3, 4)
]

job = qnx.start_execute_job(
    programs=refs,
    n_shots=[100, 100, 100],
    backend_config=qnx.QulacsConfig(),
    name=f"partial-demo-{datetime.now():%Y%m%d-%H%M%S}",
)

# --- Poll while running ---------------------------------------------------
while True:
    status = qnx.jobs.status(job)
    items = qnx.jobs.results(job, allow_incomplete=True)
    done = [r for r in items if isinstance(r, ExecutionResultRef)]
    print(f"job={status.status.name}: {len(done)}/{len(items)} items have results")

    for ref in done:
        result = ref.download_result()  # complete — or shots-so-far on
        print(f"  item {ref.job_item_integer_id}: "  # streaming Qsys backends
              f"{dict(result.get_counts())}")
    for ref in [r for r in items if not isinstance(r, ExecutionResultRef)]:
        print(f"  item {ref.job_item_integer_id}: pending "
              f"({ref.last_status.name}) {ref.last_message}")

    if status.status.name in ("COMPLETED", "ERROR", "CANCELLED"):
        break
    time.sleep(2)

# Default behaviour (allow_incomplete=False) raises unless the job finished:
final = qnx.jobs.results(job)
print(f"\nFinal: {len(final)} results, total HQC cost: {qnx.jobs.cost(job)}")
