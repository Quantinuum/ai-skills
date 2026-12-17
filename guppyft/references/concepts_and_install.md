# Concepts, layers and installation

Provenance: Quantinuum Nexus Developer Platform v26.2 (`quantinuum-nexus~=26.2.0`:
`guppyft 0.7.2`, `guppylang 1.2.5`, `selene-sim 0.3.8`), checked against
<https://docs.quantinuum.com/guppy/ft/>.

## What guppyft is

Guppy FT (`guppyft`) extends Guppy with fault-tolerant tooling:

- a framework for defining **QEC architectures**. An architecture is a code definition,
  its logical gadgets and their physical implementations, the passes that encode
  programs, and runtime resource policies (QEC-cycle insertion, state factories);
- **transformations** between three abstraction layers;
- **verification** of Clifford gadgets and stabilizer-state preparation against a
  stabilizer-code definition.

Encoded programs keep full Guppy control flow, including mid-circuit measurement,
branching, loops, dynamic allocation and qubit reuse.

## Three layers and three passes

| Layer | What the program contains | Who writes it |
|---|---|---|
| Computational | `guppylang.std.quantum` ops; assumes a noiseless device | QEC-agnostic users |
| Logical | the architecture's logical API (e.g. `guppyft.code.steane.logical`) | QEC co-design users |
| Physical | logical gadgets expanded to physical circuits; ready to run | produced by guppyft |

| Pass | From → to | Steane method |
|---|---|---|
| `compile` | computational → logical (also inserts QEC cycles and resource prep) | `SteaneInstance.compile(pkg)` |
| `implement_ops` | logical → physical (links opaque logical ops to implementations) | `SteaneInstance.implement_ops(pkg)` |
| `encode` | `compile` then `implement_ops` | `SteaneInstance.encode(pkg)` |

All passes take and return a `hugr.package.Package`, the output of
`guppy_fn.compile()`. Pass `as_bytes=True` to `encode` or `implement_ops` to skip
re-parsing; `EmulatorBuilder.build` accepts bytes as well.

## User personas

1. **QEC-agnostic users** write ordinary Guppy, then call `SteaneBuilder.new(n_blocks=n).build().encode(...)`.
   See [steane_encoding.md](steane_encoding.md).
2. **Co-design users** write against the logical API (`guppyft.code.steane.logical` or
   `guppyft.code.helix.logical`) and choose where QEC cycles and magic-state injections
   go. See [logical_programs.md](logical_programs.md).
3. **Architecture developers** write primitives, verify them, and wire up an
   `EncodeSpec`. See [verification.md](verification.md) and
   [architecture_development.md](architecture_development.md).

## Module map (0.7.2)

| Module | Contents |
|---|---|
| `guppyft.code.steane.encode` | `SteaneBuilder`, `SteaneInstance`, `QECPolicy`, `QECStyle` (`Reichardt`, `Steane`, `Knill`), `RUSStateFactoryConf` |
| `guppyft.code.steane.logical` | Steane logical API: `Qubit`, `Measurement`, gates, `qec_cycle`, `prep_t_state`, `inject_t` |
| `guppyft.code.steane.primitives` | physical gadgets on `LogicalBlock[7]` (`reichardt_qec_cycle`, `steane_{x,z}_qec_cycle`, `knill_qec_cycle`, ...) plus `CODE_DEF` (Steane `StabilizerCode`) |
| `guppyft.code.helix.logical` | C4-Helix 2-qubit-per-block logical API: `Block`, `TState`, `LogicalMeasurement`, block/inter-block gates, `qec_cycle` |
| `guppyft.encode` | `encode`, `EncodeSpec`, `ReplacementCompiler`, `ImplementOps(Spec)`, `OpReplacements`, `TyReplacements`, `EncodingArchitectureInstance`, `AnnotatingArchitectureInstance`, `annotate_encoding`, `UncompilableError` |
| `guppyft.globals` | `with_global`, `map_global` (thread architecture state through a program) |
| `guppyft.std` | `LogicalBlock`, `LogicalMeasurement`, `decode`, `state_factory` (`PreBlock`, `StateFactory`) |
| `guppyft.decompose` | `ComparatorRzDecomposer`, `ToffoliDecomposer` |
| `guppyft.verify` | `valid_clifford_implementation`, `valid_stabilizer_state_preparation` |
| `guppyft.code_def` | `StabilizerCode`, `CodeDefinitionError` |

## Installation

```bash
pip install "quantinuum-nexus~=26.2.0"   # or: pip install -r guppyft/requirements.txt
```

- Requires **Python ≥ 3.12**. Installing the platform metapackage pulls in aligned
  `guppyft`, `guppylang`, `selene-sim`, `tket`, `hugr`, `qnexus`, and `zixy` (Pauli
  algebra for the verifier).
- Check the installed versions with
  `python -c "import importlib.metadata as m; print(m.version('guppyft'), m.version('guppylang'))"`.
- The source is at <https://github.com/Quantinuum/guppyft>. Report bugs on its issue
  tracker.

## Version notes

- This skill targets **guppyft 0.7.x** (Nexus Developer Platform v26.2).
- `guppyft.code.helix.logical` provides the logical co-design API for C4-Helix; physical
  lowering for Nexus Console architectures is performed server-side via the Nexus Console.
  Iceberg encoding is handled strictly inside the Nexus Console (see
  <https://docs.quantinuum.com/guppy/ft/examples/iceberg_encoding.html>).
- `guppylang.emulator` (`EmulatorBuilder`, `EmulatorInstance`) is the supported way
  to run encoded packages locally. For the general emulator API, use the selene skill.
