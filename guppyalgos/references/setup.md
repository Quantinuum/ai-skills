# Setup and source provenance

This skill's source-derived API references and inventory describe released
[`Quantinuum/guppyalgos`](https://github.com/Quantinuum/guppyalgos) **v0.2.0**
(commit **4f7fc69dd0f10f4cbad8a1d1648fe852d554e064**), as shipped in the
[Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
(`quantinuum-nexus~=26.2.0`). Preserve [upstream attribution](UPSTREAM_NOTICE.md)
and the [upstream license](UPSTREAM_LICENSE.txt) with the derived excerpts.

## Install

Use a fresh CPython 3.12–3.14 (`>=3.12, <3.15`; Python 3.14 is unsupported on
Intel macOS) environment for validation. From the skill root:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python -m pip freeze
.venv/bin/python scripts/run_examples.py
```

`requirements.txt` installs `"quantinuum-nexus~=26.2.0"` (which provides the
released `guppyalgos==0.2.0` wheel, `guppylang==1.2.5`, `selene-sim==0.3.8`,
and `zixy==0.4.6`) alongside `numpy` and `scipy`. Note that `quantinuum-nexus`
is a dependency metapackage with no `quantinuum_nexus` Python module — import
`guppyalgos` directly, and do not downgrade to the legacy `guppyalgos 0.1.0`
wheel (which targeted Guppy `<1.1`). Record the actual resolved versions and
Python version with each run.

For an existing user project, use its lockfile and environment rather than
changing dependency versions silently. Print metadata and import paths when
diagnosing conflicting installations:

```sh
python -c 'import guppyalgos, importlib.metadata as m; print(guppyalgos.__file__); print({p:m.version(p) for p in ("guppyalgos", "guppylang", "selene-sim", "zixy")})'
```

No private registry or QPU credentials are required for the base examples.
Optional THC chemistry preprocessing and Numba angle synthesis have separate
dependencies; see the relevant reference. Do not copy obsolete private-registry
setup instructions into a public user project.

## Validation

Run [all examples](examples.md) using [the suite runner](../scripts/run_examples.py).
The runner rejects optimized Python execution (`-O` or `PYTHONOPTIMIZE`),
because the examples rely on assertions. It launches each example in a separate process, enforces a per-example timeout,
and returns nonzero for failures or timeouts. On POSIX, timed-out examples
and their compiler/simulator children are killed as a process group before
continuing. Windows uses `taskkill /T /F`; that fallback is not validated here. With no `--output`, evidence is
written to a unique system temporary directory, whose path is printed. An
explicit `--output` is resolved relative to the caller's working directory.
The evidence includes PEP 610 installation provenance (`guppyalgos_source`),
including the resolved commit for a Git installation. Keep run logs and generated
artifacts outside the skill repository.

```sh
.venv/bin/python scripts/test_helpers.py -v
.venv/bin/python scripts/run_examples.py --help
.venv/bin/python scripts/run_examples.py --pattern 'block_*.py' --timeout 180
```

Inspect numerical assertions and outputs, not just exit codes. The suite has
19 examples with quantum semantic checks, one classical THC preprocessing
example, and one THC SELECT check/compile example. The latter does not validate
a projected molecular Hamiltonian. Optional chemistry and Numba paths require
separate testing; API coverage is not execution coverage. Local Selene simulation
requires a writable compiler cache and permission to bind its localhost socket.
No QPU or Nexus submission is part of this validation workflow.

Store exact dependency versions, commands, results, documentation-check dates,
and fresh-agent evaluations in the pull-request evidence. Historical validation
from the source skill is not evidence that a new installation passes.

## Updating this skill

Compare both metadata and source; a version string alone is insufficient for
unreleased checkouts. Run `scripts/inventory_api.py PATH_TO_REPOSITORY` to inspect
the API, or pass `--output /tmp/new-api.json` for a new inventory. Diff against
`references/api_inventory.json`. Audit changed signatures, exports, inverse
conventions, and edge cases, then rerun affected examples and the full example
suite. A successful inventory audit means documentation coverage, not semantic
validation of every parameter choice.

Authoritative upstream resources:

- [Getting started](https://docs.quantinuum.com/guppy/algorithms/getting-started.html)
- [Source at v0.2.0 (`4f7fc69dd0f10f4cbad8a1d1648fe852d554e064`)](https://github.com/Quantinuum/guppyalgos/tree/4f7fc69dd0f10f4cbad8a1d1648fe852d554e064)
- [Guppy language](https://docs.quantinuum.com/guppy/)
