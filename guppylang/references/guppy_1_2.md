# Guppy 1.2 development and validation

This skill targets **guppylang 1.2.5** as shipped in
[Quantinuum Nexus Developer Platform v26.2](https://docs.quantinuum.com/platform/releases/)
(`quantinuum-nexus~=26.2.0`), on CPython 3.12–3.14 (Python 3.14 is unsupported on
Intel macOS). Avoid unpinned `guppylang` installs so PyPI `guppylang 1.3+` does
not drift ahead of Platform v26.2. The [historical 1.1 guide](guppy_1_1.md)
remains useful for older projects.

## Key `1.2.1`–`1.2.5` behavior and compiler fixes

- **Decoupled Selene dependencies (`1.2.1`):** `guppylang` no longer pulls in
  `selene-sim` by itself; `quantinuum-nexus~=26.2.0` installs both `guppylang`
  and the matching Selene stack (`selene-sim==0.3.8`).
- **Stricter modifier checks (`1.2.1`–`1.2.4`):**
  - Whole-value uses of structs or tuples mixing quantum and classical fields are
    rejected inside `with dagger:` blocks (access individual classical or qubit
    fields instead).
  - Linearity and qubit-containment checks inside `with control(...):` properly
    inspect nested struct, tuple, and enum fields.
  - Class and method docstrings inside `@guppy.unitary` classes are ignored cleanly
    instead of triggering definition errors.
- **Protocol vs. struct decorator validation (`1.2.4`):** `@guppy.require` is
  rejected inside `@guppy.struct`, and `@guppy.declare` is rejected inside
  `@guppy.protocol` (use `@guppy.require` for protocol methods).
- **Comptime & struct coercions (`1.2.4`–`1.2.5`):** `@guppy.comptime` functions
  support `@link_name` and qualified names, and coercion/overload resolution for
  structs in `comptime(...)` expressions and field assignments are fixed.
- **TKET compile-time passes (`1.2.2+`, `tket 0.15.18`):** `tket.passes.PauliGraphResynthesis`
  supports phase folding, greedy 2-qubit gate reduction, and TODD-based T-gate
  optimization (`t_optimization=True` on unitary Clifford + T subroutines), and
  Guppy recomputes used HUGR extensions after optimization passes run (`1.2.3`).
  See [optimizer.md](optimizer.md).

## Choose the relevant reference

| Task | Reference |
|---|---|
| Assemble linear registers, use frozen lookup tables, aliases, enums, or runtime math | [Advanced data](advanced_data.md) |
| Distinguish mutable struct moves from repeated borrows and frozen values | [Types and data](types_and_data.md) |
| Generate circuits with generic sizes or type-level arithmetic | [Comptime](comptime.md) |
| Apply TKET optimization passes (`PauliGraphResynthesis`, T-opt, `PytketHugrPass`) | [Optimizer](optimizer.md) |
| Register an interface and link separately compiled implementations | [Libraries](libraries.md) |
| Supply custom inverse/control synthesis and preserve coherent phases | [Custom modifiers](custom_modifiers.md) |
| Pass runtime arguments, collect analysis, or diagnose panics | [Guppy emulator facade](emulator.md) |

These guides describe current capabilities, including features introduced before
1.2. General enum pattern matching and payload extraction remain unsupported.
Custom modifier implementations require semantic validation; successful checking
does not prove equivalence to the intended unitary.

## Validate in a fresh environment

From the repository root, use an isolated CPython `>=3.12, <3.15` environment
aligned to `quantinuum-nexus~=26.2.0`:

```bash
uv venv /tmp/guppy-skill-validation --python 3.13
uv pip install --python /tmp/guppy-skill-validation/bin/python \
    -r guppylang/requirements.txt pytest ruff mypy pyyaml qiskit pytket-qiskit
/tmp/guppy-skill-validation/bin/python -m pip check
/tmp/guppy-skill-validation/bin/python -m pytest -q guppylang/tests
/tmp/guppy-skill-validation/bin/ruff check guppylang/tests \
    guppylang/examples/19_data_and_ownership.py \
    guppylang/examples/20_library_linking.py \
    guppylang/examples/21_custom_modifiers.py \
    guppylang/examples/22_emulator_analysis.py
/tmp/guppy-skill-validation/bin/mypy guppylang/tests
uv pip freeze --python /tmp/guppy-skill-validation/bin/python
```

Run all 22 scripts in `guppylang/examples/` as well. The Qiskit section of example
12 requires the optional packages above. Tests import the new examples directly
and exercise ownership failures, zero-sized register transfers, runtime math,
library linking, coherent modifiers, branch analysis, and panic diagnostics.
Mypy checks host-side tests; Guppy `.check()` checks embedded-language semantics.
All of these checks run locally.

## Sources and provenance

Ported from [guppylang-best-practises PR #5](https://github.com/quantinuum-dev/guppylang-best-practises/pull/5),
merged as [`f4eb7ba894462bef744f3be2b15d472cdbf6cca7`](https://github.com/quantinuum-dev/guppylang-best-practises/commit/f4eb7ba894462bef744f3be2b15d472cdbf6cca7).
The public copy retains its existing examples and detailed 1.1 guidance. The four
imported examples are numbered 19–22 here to preserve existing paths.

Official documentation checked on 2026-11-04:

- [Language guide](https://docs.quantinuum.com/guppy/language_guide/language_guide_index.html)
- [Arrays](https://docs.quantinuum.com/guppy/language_guide/data_types/arrays.html)
- [Type aliases](https://docs.quantinuum.com/guppy/language_guide/data_types/aliases.html)
- [Libraries](https://docs.quantinuum.com/guppy/language_guide/libraries.html)
- [Custom modifiers](https://docs.quantinuum.com/guppy/language_guide/modifiers/custom.html)
- [Emulator API](https://docs.quantinuum.com/guppy/api/emulator.html)
- [Release notes](https://docs.quantinuum.com/guppy/release_notes.html)

Verify version-sensitive behavior against the installed package. Record exact
Python, compiler, runtime, simulator, and optional integration versions in the PR
validation evidence; a tested version is not a permanent compatibility promise.
