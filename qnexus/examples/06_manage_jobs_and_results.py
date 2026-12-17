"""Query jobs, filter by status, re-fetch old results, persist refs to disk.

Everything here is read-only against data created by the other examples.
"""

from pathlib import Path

import qnexus as qnx
from qnexus.models.job_status import JobStatusEnum

project = qnx.projects.get_or_create(name="qnexus-skill-examples")
qnx.context.set_active_project(project)

# --- List jobs in the project --------------------------------------------
jobs = qnx.jobs.get_all(project=project)
print(f"{jobs.count()} jobs in project")
df = jobs.df()
print(df[["name", "job_type", "last_status"]].head(10).to_string())

# Filter server-side: e.g. only completed execute jobs
completed = qnx.jobs.get_all(
    project=project, job_status=[JobStatusEnum.COMPLETED]
).list()

# --- Re-fetch results from an old job (no need to keep the JobRef) -------
execute_jobs = [j for j in completed if j.job_type == "execute"]
if execute_jobs:
    job = qnx.jobs.get(id=execute_jobs[0].id)  # or get(name="...")
    result_refs = qnx.jobs.results(job)
    first = result_refs[0]
    print(f"\nJob '{job.annotations.name}':")
    print(f"  items: {len(result_refs)}, HQC cost: {qnx.jobs.cost(job)}")
    result = first.download_result()
    if hasattr(result, "get_counts"):
        print(f"  counts: {dict(result.get_counts())}")
    backend_info = first.download_backend_info()
    print(f"  ran on: {backend_info.device_name}")

    # --- Persist the ref for a later session -----------------------------
    path = Path("saved_job_ref.json")
    qnx.filesystem.save(ref=job, path=path, mkdir=True)
    reloaded = qnx.filesystem.load(path=path)
    assert reloaded.id == job.id
    print(f"  ref saved+reloaded via {path}")
    path.unlink()
else:
    print("No completed execute jobs yet - run example 04 first.")
