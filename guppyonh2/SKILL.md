---
name: guppyonh2
description: Use only when the user wants help running a Guppy program on Quantinuum System Model H2 or Reimei. Write, port, debug and compile H2/Reimei-compatible Guppy programs using hugr-qir, check their QIR with the matching H2 or Reimei syntax checker, and submit and retrieve results through Quantinuum Nexus.
---

# Guppy programs on H2 and Reimei with hugr-qir

Write the quantum program in Guppy, compile it to HUGR, and use `hugr-qir` to
produce QIR for System Model H2 or Reimei hardware. Keep the distinction
between Guppy language validity, QIR compilation, target-service acceptance and
result correctness.

Use the repository’s `guppylang` skill to write and debug
Guppy programs, and its `qnexus` skill to support Nexus
authentication, project/device selection, submission and result retrieval.

## Write the program

Read [valid Guppy that needs special care on H2](references/h2_constraints.md)
for supported patterns and paired failures. Focus on H2 compatibility rather
than reteaching ordinary Guppy structs, generics or function syntax.

- Write measurement-, RNG- and shot-dependent conditionals in pure `@guppy`
  functions. Python/comptime constructs the program; it does not make runtime
  decisions. Read measurements with `.read()` before Boolean use or output.
- Make bounded loop limits known at compile time. Put runtime success conditions
  inside that fixed bound and output exhaustion explicitly. Do not silently
  truncate an unbounded algorithm or omit its required failure corrections.
- Do floating-point arithmetic for gate parameters inside `angle(...)`, with
  compile-time known operands. Angles use half-turns. For runtime angle choices,
  branch in Guppy among constant gate parameters.
- Keep quantum operands resolvable during compilation. Fixed arrays and loops
  work; unresolved runtime qubit indexing may fail. Consume or return allocated
  qubits and RNG contexts. Use `measure_and_reset` when a qubit must be reused.
- Use positive compile-time constant divisors for integer division/modulo,
  nonnegative (`nat` or constant `>= 0`) exponents for `**`, and validate
  signed arithmetic/output against the installed compiler/runtime.
  Simplify collection storage and control flow before QIR emission.
- Emit at least one `output(...)` call and at least one quantum measurement:
  `hugr-qir` 0.4.x rejects output-free, measurement-free, conditional-output,
  and duplicate-tag programs directly at compile time. Use constant, unique
  output tags executed unconditionally on every run for bool/int/nat values or
  supported arrays. Record failure flags instead of `exit`/`panic` postselection.

For random gates and shot-dependent parameters, read
[RNG and shot control](references/rng_and_shots.md). Distinguish platform RNG
from explicit Guppy PCG state; retain shot indices, seeds and parameter choices.
Do not infer RNG correctness from a fixed seed or a successful compilation.

## Compile, check and execute

1. Follow [compilation and export](references/setup.md): check the Guppy
   entrypoint, compile to HUGR, then call `hugr_to_qir` with
   `target="quantinuum-hardware"`, `validate_qir=True` and explicit BITCODE output.
   Keep compiler errors rather than bypassing validation. Inspect LLVM IR for
   diagnostics, but upload binary bitcode to Nexus.
2. Follow [Nexus submission and results](references/submission_results.md).
   Use the authenticated account and explicitly selected project; check device
   access. Submit the exact program to `H2-2SC`, `H2-1SC`, or `Reimei-1SC`,
   matching the intended H2 or Reimei target. Local QIR validation, Selene and
   qir-runner do not prove target service acceptance. A service may transform
   the submitted IR before rejecting it.
3. Require syntax-checker completion before execution. Its outputs are dummy
   data. Check availability, quotas and estimated cost, and obtain explicit
   confirmation immediately before billed H2 or Reimei emulator/hardware execution.
   Use the qnexus skill for live account and submission operations when available.
4. Retrieve actual H2 or Reimei results, convert with
   `ExecutionResultRef.download_h2_qsysresult()`, and check expected tags/types,
   shot completeness and mathematical invariants. Keep partial data and job IDs;
   do not automatically resubmit failed jobs.

## Start from an example

Run examples from the repository root. Their default runs are offline:
compilation, synthetic decoding or a mocked SDK demonstration. The shared
[_checks.py](examples/_checks.py) exports HUGR/IR/bitcode with `--output-dir`.

| Program pattern | Example |
|---|---|
| Bell program with Z/X readouts | [bell_zx.py](examples/bell_zx.py) |
| Fixed arrays and helper borrowing | [ghz_array.py](examples/ghz_array.py) |
| Runtime measurement and correction | [feedforward_reset.py](examples/feedforward_reset.py) |
| Compile-time attempt cap, runtime stopping | [bounded_retry.py](examples/bounded_retry.py) |
| Gate arithmetic inside angle(...) | [native_rotations.py](examples/native_rotations.py) |
| Explicit Guppy PCG state | [native_pcg_rng.py](examples/native_pcg_rng.py) |
| Platform RNG and constant qubit operand | [hardware_rng.py](examples/hardware_rng.py) |
| Fixed ansatz with shot-dependent angles | [shot_seeded_ansatz.py](examples/shot_seeded_ansatz.py) |
| Shot parity and shot-derived seed | [shot_dependent.py](examples/shot_dependent.py) |
| Finite runtime array index that resolves during compilation | [finite_array_selection.py](examples/finite_array_selection.py) |
| Runtime integers with fixed positive divisors | [integer_arithmetic.py](examples/integer_arithmetic.py) |
| Boolean, nat and nonnegative int arrays | [array_outputs.py](examples/array_outputs.py) |
| Fixed Stack/Queue operations that simplify away | [static_collections.py](examples/static_collections.py) |
| Quantum-only barrier operands | [barriers.py](examples/barriers.py) |
| Statically expandable recursion | [bounded_recursion.py](examples/bounded_recursion.py) |
| Installed compiler's RNG advance support | [hardware_rng_advance.py](examples/hardware_rng_advance.py) |
| Guppy-valid programs rejected in conversion | [rejected_features.py](examples/rejected_features.py) |
| Compile, submit, retrieve and count Bell results | [qir_job_workflow.py](examples/qir_job_workflow.py) |
