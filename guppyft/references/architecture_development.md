# Developing a QEC architecture with guppyft

Applies to guppyft 0.7.2 (`quantinuum-nexus~=26.2.0`), following the upstream "QEC architecture developer guide".
Example: [09_toy_architecture.py](../examples/09_toy_architecture.py) (pure-Python
3-qubit repetition code, end to end).

Read the reference implementation alongside this page. It is in the installed package
at `guppyft/code/steane/{primitives,logical,encode}.py`; find it with
`python -c "import guppyft, os; print(os.path.dirname(guppyft.__file__))"`.

## Contents
- [Milestones](#milestones)
- [1. Primitives](#1-primitives)
- [2. Logical API](#2-logical-api)
- [3. End-to-end encoding](#3-end-to-end-encoding)
- [Pure-Python shortcut (no logical layer)](#pure-python-shortcut-no-logical-layer)
- [API reference: guppyft.encode and guppyft.globals](#api-reference-guppyftencode-and-guppyftglobals)
- [Pitfalls](#pitfalls)

## Milestones

| Milestone | Target use | Work | Needs Rust? |
|---|---|---|---|
| 1. QEC primitives | QEC prototyping and benchmarking | Physical gadgets as Guppy functions, verified with `guppyft.verify` | No |
| 2. Logical API | Application/QEC co-design, logical programs, logical passes | HUGR extensions (ops + types) + Guppy bindings + resource structs + compile/implement_ops passes | **Yes**, for the extensions |
| 3. End-to-end encoding | "Push-button" encoding of user programs | Builder → instance with a runtime global `STATE`, allocation, factories and QEC insertion | No (on top of 2) |

Target the milestone that fits the architecture's maturity. For prototyping without
Rust, use the [pure-Python shortcut](#pure-python-shortcut-no-logical-layer)
(example 09), which reaches end-to-end encoding of `guppylang.std.quantum` programs
without a logical layer.

## 1. Primitives

A **primitive** is a Guppy function implementing one fundamental physical building
block: state preparation, syndrome extraction, a transversal gate, magic-state
preparation, or injection. Put them in a `primitives` module. Write them with
`guppylang.std.quantum` or, for the native gate set, `guppylang.std.qsystem` (see the
guppylang skill). Operate on a block struct such as `guppyft.std.LogicalBlock[N]`
(field `data_qs: array[qubit, N]`).

Guidelines:

- **Keep primitives fundamental.** Magic-state prep and injection are separate
  primitives; "T gate = prep + inject" is a *composite*. Composites belong in the
  logical module only, not in the HUGR extension. Prefix internal helpers with `_`.
- **Verify every Clifford primitive** with `valid_clifford_implementation` /
  `valid_stabilizer_state_preparation` in the test suite (see
  [verification.md](verification.md)). Include negative controls.
- **Defer `.read()`.** Reading a measurement blocks the runtime. Return unread
  `Measurement`s and read as late as possible, so RUS preparations can run in parallel.
- For RUS preparation, return a `guppyft.std.state_factory.PreBlock[N, F]`
  (`logical_block` + unread `flag_outcomes: array[Measurement, F]`). Its
  `.force_check() -> Option[LogicalBlock[N]]` reads the flags and discards the block on
  failure. `StateFactory[N, F, MAX_BATCH].new(prep_routine, max_attempts)` then
  `.get_state()` (or `.get_state_with_batch_size_limit(limit)` to dynamically cap batch
  preparation against remaining block budget) prepares batches in parallel, keeps surplus
  states and calls `exit("StateFactory ran out of attempts!")` when exhausted. Call
  `.discard()` at teardown.

## 2. Logical API

1. **Logical HUGR extensions (Rust).** Define two extensions, one for ops and one for
   types, so they can be versioned separately with semver. Follow the Steane
   `extensions/src/steane/ops.rs` and `types.rs` in the guppyft **source repository**
   (github.com/Quantinuum/guppyft), then run `just gen-extensions` there to emit the JSON
   definitions. A pip install alone cannot do this.
   Ops should mirror the public primitives one-to-one.
2. **Guppy bindings.** Follow `guppyft/code/steane/logical.py`. Custom linear types use
   `@custom_type(...)`, ops use `@hugr_op(logical_op(<op_def>))` (`logical_op` is a
   private helper in `guppyft.code._util`), and allocation/measurement ops have
   `effects=[Effect.ANY]`. Write composites (such as `t`) as `@guppy` functions over
   logical ops only, with no `guppylang.std.quantum` calls.
3. **Resource structures** (optional): factories (`PreBlock`/`StateFactory`), and
   managers for measurements or QEC cycles.
4. **Passes:**
   - `compile` (computational → logical). For 1:1 mappings use
     `guppyft.encode.ReplacementCompiler` (below). More complex architectures need a
     custom `LogicalCompiler` with `compile(pkg)`, `may_compile(pkg)` and
     `check_may_compile(pkg) -> UncompilableError | None`.
   - `implement_ops` (logical → physical): link each logical op to its primitive
     implementation (below).
   - Optional logical passes (`EncodeSpec.logical_passes`), such as QEC insertion or
     block-packing optimisation for k>1 codes.

## 3. End-to-end encoding

Write a frozen builder (`with_*` config methods, `build(n_blocks)`) that returns an
instance holding an `EncodeSpec`, like `SteaneBuilder`/`SteaneInstance`. Runtime
resource management uses a **global state struct**:

- `STATE` (a `@guppy.struct`, generated per instance so sizes can be `comptime`) holds
  blocks (`array[Option[Block], n_blocks]`), a stack of free addresses, factories and
  per-block QEC cost counters.
- Addresses are handles such as `(block_id, qubit_id)` tuples (Steane), so k>1 codes
  can resolve gate addressing at runtime with `if`s. Allocation pops an address and
  freeing pushes it back. On exhaustion, call `exit("...")`; Steane uses
  `allocate_next_addr: No more logical qubits to allocate`.
- The program wrapper creates the state, runs the user program inside `with_global`,
  and drops the state. Each op implementation accesses it with `map_global`.
- Runtime classical work (adaptive decompositions, address resolution) is allowed but
  can stall the device. Keep it cheap.
- Store your encoding's parameters on the HUGR with
  `guppyft.encode.annotate_encoding(pkg, "<name>", params)` (JSON-serialisable).

## Pure-Python shortcut (no logical layer)

Example 09 replaces the computational `tket.quantum` ops **directly** with Guppy
implementations, using `EncodeSpec(implement_ops=...)` with no `compile` stage and no
Rust:

```python
@guppy.struct
class STATE:
    blocks: array[Option[array[qubit, 3]], comptime(n_blocks)]
    free: Stack[int, comptime(n_blocks)]

@guppy
@link_name("link.rep3.X")
def _X(i: int) -> int:                       # qubit handle type = int (block index)
    @guppy
    def _impl(state: STATE @ owned, i: int) -> tuple[STATE, int]:
        blk = state.take(i)
        for j in range(3):
            x(blk[j])
        state.put(i, blk)
        return state, i
    return map_global(_impl, i)              # returns int, NOT tuple[int]

# new_state/drop_state: @guppy.declare + @guppy definitions sharing one @link_name
lib = GuppyLibrary.from_members(new_state, drop_state, _QAlloc, _X, ...).compile()

ops = (
    OpReplacements()
    .with_generated_decls({
        ("tket.quantum", "QAlloc"): "link.rep3.QAlloc",
        ("tket.quantum", "X"): "link.rep3.X",
        ("tket.quantum", "CX"): "link.rep3.CX",
        ("tket.quantum", "MeasureFree"): "link.rep3.MeasureFree",
        ("tket.measurement", "Read"): "link.rep3.Read",   # bool -> bool
        ("tket.quantum", "QFree"): "link.rep3.QFree",
    })
    .gen_missing_decls_from_lib(lib)   # REQUIRED in guppyft 0.7+: extracts FuncDecl signatures
)
ops.register_for_elimination_check("tket.quantum")    # fail loudly on unsupported gates

def build_wrapper(func):
    @guppy
    def wrapper() -> None:
        state = new_state_decl()
        state = with_global(state, func)
        drop_state_decl(state)
    return wrapper

spec = EncodeSpec(implement_ops=ImplementOps.for_spec(
    ImplementOpsSpec(ops=ops, build_wrapper=build_wrapper, libs=[lib])))
physical = guppyft.encode.encode(program.compile(), spec)
```

Each `(extension, op)` implementation takes the replaced types in the op's signature
order. For example, `QAlloc: () -> H`, `X: H -> H`, `CX: (H, H) -> (H, H)`,
`MeasureFree: H -> M`, `Read: M -> bool`, `QFree: H -> None`. Here `H` is your qubit
handle type and `M` your measurement type (the toy uses `int` and `bool`). Programs
must lower to exactly the ops you implement. `measure(q)` gives `MeasureFree` + `Read`,
and `qubit()` gives `QAlloc`.

## API reference: guppyft.encode and guppyft.globals

| API | Notes |
|---|---|
| `encode(pkg_or_fn, spec, *, passes=None, as_bytes=False)` | Four stages: computational `passes` (default `[Normalize()]`), `spec.compile`, `spec.logical_passes`, `spec.implement_ops`. Single-module, non-module-rooted packages only. |
| `EncodeSpec(*, compile=None, logical_passes=None, implement_ops=None)` | Any stage may be `None` (skipped). |
| `ReplacementCompiler(op_replacements, compound_op_replacements={}, ty_replacements={}, extensions=None)` | `op_replacements[(ext, op)] = (tgt_ext, tgt_op, type_args)` for 1:1 swaps. `compound_op_replacements[(ext, op)] = guppy_fn \| Hugr \| Package` to expand into a subprogram (Steane maps `T` → `logical.t`). `ty_replacements[(ext, ty)] = (tgt_ext, tgt_ty)`. `extensions` is an `ExtensionRegistry` that resolves target ops. An op in both dicts raises `ValueError`. `tket.debug` is always unsupported. |
| `ImplementOpsSpec(*, ops, tys=TyReplacements().with_defaults(), build_wrapper=identity, libs=[], adapt_rotation_inputs=False)` | `tys` lists the **source** types to replace (defaults: `tket.measurement` measurement and `prelude.qubit`); targets come from the implementation signatures. `libs` are compiled `GuppyLibrary` packages (or `bytes`) linked in. Set `adapt_rotation_inputs=True` when implementations take Guppy `angle` tuples for HUGR rotation inputs. |
| `OpReplacements()` | `.with_func(op, guppy_fn)` / `.with_funcs({...})` (fn needs `@link_name`), `.with_generated_decl(op, link_name)` / `.with_generated_decls({...})` (placeholder; **must** call `.gen_missing_decls_from_lib(lib_pkg)` before running `implement_ops`), `.register_for_elimination_check(ext_id)` (returns `None`, so do not chain it). `op` may be `(ext, name)` or an `OpDef`. |
| `TyReplacements()` | `.with_type(ty_or_(ext, name))`, `.with_types([...])`, `.with_defaults()`. |
| `ImplementOps.for_spec(spec)` / `.for_spec_generator(lambda pkg: spec)` | Callable `(pkg, *, as_bytes=False)`. Use the generator when the spec depends on the program. |
| `annotate_encoding(pkg_or_hugr, name, params)` | Writes `qnt.nexus.compilation` metadata on the module root; returns `None`. |
| `UncompilableError` | Raised by `check_may_encode`. `LogicalCompiler.check_may_compile` *returns* it for unsupported ops (`ReplacementCompiler` only checks `tket.quantum` ops against its two dicts), but raises it for `tket.debug`. `encode()` itself runs no pre-check, so call it yourself. |
| `guppyft.globals.with_global(state, fn, *args)` | Runs `fn` with global state available. Returns `(final_state, *fn_results)`; with a `None`-returning `fn` you get just the state. |
| `guppyft.globals.map_global(impl, *args)` | Calls `impl(state @owned, *args) -> STATE \| tuple[STATE, *R]` on the current global state. Returns `R` without the state: `None` if only the state is returned, and a **single value unwrapped** (not a 1-tuple). |

## Pitfalls

| Symptom | Cause / fix |
|---|---|
| `ValueError: Op replacement spec is unfinished: Function declarations are missing: ...` | You called `with_generated_decl(s)` without `.gen_missing_decls_from_lib(lib)` (or the `@link_name` is missing/private in `lib`). Call `ops.gen_missing_decls_from_lib(lib)` after `lib.compile()`. |
| ``Expected `(int)`, got `int` ``-style type error in an implementation | `map_global` unwraps single results. Declare the outer function as returning `int`, not `tuple[int]`. Steane's handle is `tuple[int, int]`, and its 1-result ops return that handle directly. |
| `RuntimeError: ... Extension tket.quantum was requested to be eliminated but tket.quantum.H at node Node(5) remains` (last line of a "Caused by" chain) | The program uses an op you did not implement. Add an implementation, or reject it earlier with a `check_may_encode`-style pre-check. |
| `RuntimeError: Could not successfully run the implement ops pass ... Could not validate hugr after replacement ... Cannot connect int<6> to qubit` | The same unimplemented-op problem, **without** `register_for_elimination_check`: the qubit type was replaced but the leftover op still expects `qubit`. Register the check to get the clearer error above. |
| `implement_ops` fails with `... guppyft.<code>.ops.<op> ... remains` | A logical op has a binding but no implementation (Steane `rz`/`swap` in 0.4.0). |
| `RuntimeError: Could not successfully run the implement ops pass ... Could not build type replacement map ... link.rep3.Xbad` | No function in `libs` has the link name used in `OpReplacements`. Check that `@link_name` strings match and the definition is in `GuppyLibrary.from_members(...)`. |
| `passes=[]` still normalises | `encode` uses `passes or [Normalize()]`, and an empty list is falsy. Pass an explicit list of passes to replace the default. |
| Results look unencoded | You ran `implement_ops` only, and computational `qubit()`s stay physical; see [logical_programs.md](logical_programs.md). Or no op in the program matched your replacements. |
