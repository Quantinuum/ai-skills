# Projects, Context, and the Ref System

## Projects

Every circuit, program, job, and result belongs to exactly one project.

```python
import qnexus as qnx

project = qnx.projects.create(name="demo", description="...")     # errors if exists? no — creates duplicate names; prefer:
project = qnx.projects.get_or_create(name="demo")                 # idempotent by name
project = qnx.projects.get(name="demo")                           # exact match, raises unless exactly one
projects = qnx.projects.get_all(name_like="dem").list()           # filtered listing

qnx.projects.summarize(project)                # DataFrame: counts of circuits/jobs by status
qnx.projects.update(project, name=..., description=..., archive=True)
qnx.projects.delete(project)                   # DESTROYS the project and ALL its data — confirm with the user first
```

## Context: active project / properties / region

Set once per session instead of passing `project=` to every call:

```python
qnx.context.set_active_project(project)
ref = qnx.circuits.upload(circuit=c, name="bell")   # goes to the active project

with qnx.context.using_project(other_project):      # scoped override
    ...
qnx.context.get_active_project()
```

Same pattern exists for properties (`set/update_active_properties`,
`using_properties(**props)`), scope (`using_scope`), and target region
(`using_target_region("sg")`).

## Custom properties

Typed key/values attached to circuits/jobs/results for filtering. Declare on
the project first, then tag:

```python
qnx.projects.add_property(name="n_layers", property_type="int",
                          project=project, description="ansatz depth")
qnx.projects.get_properties(project).df()

from collections import OrderedDict
qnx.circuits.upload(circuit=c, name="ansatz",
                    properties=OrderedDict(n_layers=4))
qnx.circuits.get_all(properties=OrderedDict(n_layers=4)).df()   # filter by property
```

Property types: `"bool" | "int" | "float" | "string"`. Tagging with an
undeclared property fails.

## Refs

API calls return *Refs* — pydantic pointers to server-side data, not the data
itself. All Refs have `.id` (UUID), `.annotations` (name, description,
properties), `.project`, and `.df()` (one-row DataFrame).

| Ref | Data download method |
|---|---|
| `CircuitRef` | `.download_circuit()` → pytket `Circuit` |
| `HUGRRef` | `.download_hugr()` → `hugr.package.Package`, `.download_hugr_bytes()` |
| `QIRRef` | `.download_qir()` → bytes |
| `WasmModuleRef` | `.download_wasm_contents()` |
| `CompileJobRef` / `ExecuteJobRef` | via `qnx.jobs.results(job)` |
| `CompilationResultRef` | `.get_input()`, `.get_output()`, `.get_passes()` |
| `ExecutionResultRef` | `.download_result()`, `.download_h2_qsysresult()` (H2 `hugr-qir`), `.download_backend_info()`, `.get_input()` |

## Finding things: `get` vs `get_all`

Every content module (`projects`, `circuits`, `jobs`, `hugr`, `qir`,
`wasm_modules`, `gpu_decoder_configs`) has the same pair:

- `get(...)` — returns exactly one Ref; raises `NoUniqueMatch`/`ZeroMatches`
  otherwise. Filters: `id=`, `name=`, `name_like=`, `creator_email=[...]`,
  `project=`, `properties=`, `created_before/after=`, `modified_before/after=`.
- `get_all(...)` — returns a lazy `NexusIterator`:

```python
it = qnx.circuits.get_all(name_like="bell")
it.count()        # server-side count, cheap
it.list()         # DataframableList of Refs (also iterable directly)
it.df()           # pandas DataFrame — best for humans
it.summarize()    # summary DataFrame
```

`DataframableList` is a list subclass with `.df()`.

Note: `get_all` defaults to `created_after=datetime(2023, 1, 1)`; pass an
earlier datetime for older data. Sorting: `sort_filters=` accepts e.g.
`"-created"` / `"created"` / `"-modified"` / `"name"` (SortFilterEnum values).

## Persisting refs to disk

Refs are pydantic models; save/reload them to skip re-querying:

```python
from pathlib import Path
qnx.filesystem.save(ref=job_ref, path=Path("job_ref.json"), mkdir=True)
job_ref = qnx.filesystem.load(path=Path("job_ref.json"))
```

## Teams, roles, sharing

```python
team = qnx.teams.create(name="my-team")          # or qnx.teams.get(name=...)
qnx.roles.assign_team(resource_ref=project, team=team, role="Contributor")
qnx.roles.assign_user(resource_ref=project, user_email="a@b.com", role="Reader")
qnx.roles.assignments(resource_ref=project).df()
```

Roles: `Administrator`, `Maintainer`, `Contributor`, `Reader`.
