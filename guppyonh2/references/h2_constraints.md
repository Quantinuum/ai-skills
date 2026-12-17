# Valid Guppy that needs special care on H2

General Guppy syntax and ownership rules still apply. This reference explains
what changes when a Guppy program is compiled with `hugr-qir` for Quantinuum
System Model H2 and Reimei. Each pattern must pass Guppy checking and QIR
conversion; service compatibility additionally requires the matching `H2-2SC`,
`H2-1SC`, or `Reimei-1SC`.
Check the installed compiler: current documentation may describe features
absent from a stable release. Version-specific caveats below need revalidation
when upgrading.

| Valid Guppy feature | What H2 needs | Working pattern / counterexample |
|---|---|---|
| Runtime conditionals | Express the decision in pure `@guppy`; retain supported classical control | [Feedforward](../examples/feedforward_reset.py) |
| Loops and recursion | Fully expand to acyclic code with a compile-time bound/depth | [Bounded retry](../examples/bounded_retry.py), [recursion](../examples/bounded_recursion.py); unbounded retry fails |
| Runtime qubit array indexing | Resolve every quantum operand during compilation | [Boolean selector](../examples/finite_array_selection.py); RNG indexing can fail |
| Array-backed collections | Simplify internal storage/control flow away | [Fixed Stack/Queue](../examples/static_collections.py); runtime state can fail |
| Integer arithmetic (`//`, `%`, `**`) | Reduce divisors to nonzero constants; use `nat` or nonnegative constant exponents for `**` | [Arithmetic](../examples/integer_arithmetic.py); runtime divisor or signed runtime exponent fails |
| Floating-point gate expressions | Use compile-time expressions inside `angle(...)` or supported angle operations | [Rotations](../examples/native_rotations.py); float output fails |
| Output types | Emit at least one `output(...)` call with supported bool/int/nat scalars and arrays, respecting signed-value caveats | [Array outputs](../examples/array_outputs.py); output-free programs fail compilation |
| Barriers | Pass only individual qubits or qubit arrays | [Barriers](../examples/barriers.py); classical barrier arguments fail |
| `exit` / `panic` | Record failure and handle it on the host | [Exhaustion flag](../examples/bounded_retry.py); early exit fails |

[rejected_features.py](../examples/rejected_features.py) checks paired failures
without submitting them to Nexus. Ordinary Guppy structs, generics, protocols,
function values and gate modifiers do not need a separate language tutorial
here; apply these same bounds, operand, arithmetic and output constraints to
the code they generate.

## Runtime conditionals belong in pure Guppy functions

Express decisions based on measurements, RNG draws or shot indices inside
ordinary `@guppy` functions. Python and `@guppy.comptime` can construct a program
but cannot decide its runtime measurement outcomes. Read a measurement before
passing it to a Boolean helper (`from guppylang.std.qsystem import measure_and_reset, zz_phase`,
`from guppylang.std.quantum import h, measure, qubit, x`, and
`from guppylang.std.builtins import comptime, output`):

```python
@guppy
def correct(q: qubit, outcome: bool) -> None:
    if outcome:
        x(q)

# Inside the Guppy entrypoint:
outcome = measure_and_reset(q).read()
correct(q, outcome)
output("final", measure(q).read())
```

Gate arguments borrow qubits. `measure(q)` consumes a qubit; use
`measure_and_reset(q).read()` when you need it again. Consume every allocated
qubit by measurement, explicit discard or returning ownership. See
[feedforward_reset.py](../examples/feedforward_reset.py).

## Bound loops at compile time

Make the maximum number of iterations known during compilation, using a literal
or `comptime` constant. A runtime condition may suppress later attempts, but
must not determine an unbounded loop limit. `hugr-qir` must unroll the loop.

```python
# MAX_ATTEMPTS is a host constant, imported with comptime.
for _ in range(comptime(MAX_ATTEMPTS)):
    if not success:
        h(q)
        success = measure_and_reset(q).read()
        attempts += 1
output("exhausted", not success)
```

This is retry control, not a complete repeat-until-success gate protocol.
A protocol also needs its own corrections and exhaustion semantics. Do not
replace an unbounded algorithm silently. Increasing `max_loop_unroll` does not
make a runtime-only loop bound known at compile time. In `hugr-qir` 0.4.2, keep
quantum gates conditioned on `success` **inside** the bounded `for` body (a
separate `if success:` quantum branch placed immediately after the loop can
prevent loop-unroll simplification). See
[bounded_retry.py](../examples/bounded_retry.py).

The checked `hugr-qir` 0.4.2 compiler defaults to an 800-iteration expansion limit. For a larger
known bound, configure `hugr_to_qir(..., max_loop_unroll=...)` or CLI
`--max-loop-unroll`. A `@guppy.comptime` construction loop can also emit a larger
static program, but runtime measurement decisions must remain in pure Guppy.
Increasing a limit cannot make unbounded control flow finite.

Recursion has the same requirement: [bounded_recursion.py](../examples/bounded_recursion.py)
calls a recursive Guppy helper with literal depth 3. Recursion that terminates
only on a runtime measurement, including cycles across helpers, can remain
unresolved and fail compilation. Ordinary non-recursive helper calls are fine.

## Do gate floating-point arithmetic inside angle(...)

Write the gate parameter expression inside `angle(...)`. Guppy angles use
half-turns, so `angle(1.0 / 4.0)` represents pi/4 radians. For this pattern the
floating-point operands must be known at compile time; placing arbitrary
runtime floating-point arithmetic inside `angle(...)` does not make it supported.

```python
# Inside the Guppy entrypoint, with fixed qubits a and b:
h(a)
zz_phase(a, b, angle(1.0 / 4.0))
h(a)
output("a", measure(a).read())
output("b", measure(b).read())
```

Supported angle-valued arithmetic is also useful, e.g.
`theta = angle(1.0 / 2.0) - angle(1.0 / 4.0)` in the rotation example.
This does not introduce general runtime floating-point calculations.

For an angle `theta` expressed in radians, convert to half-turns within the
constructor, e.g. `angle(comptime(theta / math.pi))` with host constants;
import `math` on the host and `comptime` from `guppylang.std.builtins`.
For shot-dependent angle choices, branch in Guppy between constant gate calls;
see [shot_seeded_ansatz.py](../examples/shot_seeded_ansatz.py). Output the integer
choice, not a runtime float. See [native_rotations.py](../examples/native_rotations.py).

## Resolve runtime qubit selection

Guppy can index an array at runtime; H2 requires a known qubit for each emitted
quantum operation. A literal source index is not always necessary: the Boolean
selector below has only two possibilities and compiled successfully:

```python
selector = qubit()
h(selector)
index = int(measure(selector).read())
qs = array(qubit() for _ in range(2))
x(qs[index])
a, b = qs
output("index", index)
output("a", measure(a).read())
output("b", measure(b).read())
```

Use this inside `@guppy`, with imports as in
[finite_array_selection.py](../examples/finite_array_selection.py). For ideal
results `a == (index == 0)` and `b == (index == 1)`. The RNG-selected index in
[rejected_features.py](../examples/rejected_features.py) instead leaves a bounds
check that fails conversion. Do not infer that all finite indices work; test the
exact program. Explicit branches on named qubits are another workable pattern.

Fixed arrays, helper arguments, `measure_array` and `discard_array` follow the
same rule. Direct iteration, starred unpacking and compile-time array copying
must preserve resolvable accesses and qubit ownership. A measurement-dependent
`break` can work when the array size gives the loop a fixed maximum; it is not
an unbounded loop. See [ghz_array.py](../examples/ghz_array.py).

## Simplify collection state before QIR emission

Guppy `Stack` and `Queue` are not general H2 runtime containers. Fixed pushes
and pops can simplify away, as in [static_collections.py](../examples/static_collections.py):

```python
stack = empty_stack[int, 4]()
stack.push(3)
stack.push(5)
output("top", stack.pop())
output("next", stack.pop())
stack.discard_empty()
```

Import `empty_stack` from `guppylang.std.collections.stack` and place this in a
pure Guppy function. The example also shows FIFO `Queue`. A shot-dependent push
can leave dynamic storage or qubit addressing, so this pattern does not certify
runtime-state collections. `discard_empty()` satisfies ownership but cannot
remove such state by itself. `PriorityQueue` is unsupported in the documented compilation path. Use fixed
arrays, tuples or named variables when the collection cannot simplify.

## Use constant integer divisors, nonnegative exponents and check signed behavior

Most Guppy `int`/`nat` arithmetic can compile, including binary integer
exponentiation (`**`) added in `hugr-qir` 0.4.x when the exponent is `nat` or a
compile-time nonnegative `int` constant (e.g. `value ** nat(2)` or `value ** 3`).
An `int ** int` expression with a runtime exponent inserts a negative-exponent
panic guard and is rejected on H2. Division `//` and modulo `%` require a
compile-time nonzero divisor. The working
[integer_arithmetic.py](../examples/integer_arithmetic.py) records a bounded
runtime `value`, `value // 3`, `value % 3`, and `value ** nat(2)`. For nonnegative inputs, check
`value == 3 * quotient + remainder` and `0 <= remainder < 3` on execution results.
A divisor drawn from platform RNG remains runtime-dependent and is a rejection
case, even when its range excludes zero.

Signed division and signed/unsigned modulo need software lowering and may add
register/logic overhead. Avoid unnecessary operations, especially in large
unrolled programs. Check resource use on the actual H2 service.

Separate compiler warnings from language restrictions:

- Upstream documents a Guppy bug for negative constant divisors; avoid them in
  `//` and `%` pending a verified fix ([guppylang#2316](https://github.com/Quantinuum/guppylang/issues/2316)).
- `INT_MIN // -1` has LLVM undefined overflow behavior; do not rely on a runtime
  error or wraparound result.
- Current upstream numeric/output documentation warns that negative intermediate
  values or signed outputs can produce errors or incorrect H2 results. This is
  not a blanket claim that every negative value fails. Validate signed programs
  against their mathematical results and the installed compiler/runtime.
- `hugr-qir` 0.4.2 zero-extends raw platform RNG draws despite the
  signed API contract ([hugr-qir #415](https://github.com/Quantinuum/hugr-qir/issues/415)).
  See [RNG and shots](rng_and_shots.md). Host reinterpretation
  cannot repair a sign-dependent branch already taken on H2.

## Record supported output types

`hugr-qir` 0.4.x enforces four output and measurement rules directly at QIR
compile time (rather than deferring to the remote H2 syntax checker):

- Every program must contain at least one `output(...)` call (`Program has no outputs`).
- Every program must contain at least one quantum measurement (`Program has no quantum measurements`).
- Every `output(...)` tag must be unique (`Duplicate result tag`).
- Every `output(...)` tag must execute unconditionally once per run — move
  `output(...)` outside `if`/`else` branches and loops (`Detected conditional output tag`).

Use constant unique tags and bool/int/nat scalars or arrays. The
[array_outputs.py](../examples/array_outputs.py) records Boolean, unsigned and
nonnegative signed arrays, plus a measured probe:

```python
output("bools", array(True, False, True))
output("uints", array(nat(1), nat(2), nat(3)))
output("ints", array(4, 5, 6))
```

Import `nat` from `guppylang.std.num`. Signed arrays inherit the negative-value
caveats above. A float can be a constant gate parameter but cannot be recorded
as a Guppy float output on H2. Record a discrete angle index instead.
Preserve unexpected compiler errors separately from recognized unsupported-feature
rejections; minimize the program and report them upstream.
Decode typed results as in [submission and results](submission_results.md);
synthetic negative-value decoding does not validate negative hardware arithmetic.

For postselection, output success/exhaustion instead of terminating with `exit`
or `panic`. Both are unsupported for H2, including compiler-inserted reachable
panic paths such as unresolved bounds checks.

## Restrict barriers to quantum operands

Use `barrier(q)` or `barrier(qs)` for a qubit array, as in
[barriers.py](../examples/barriers.py). General Guppy can express a barrier
containing classical values, but `barrier(q, 1)` fails H2 conversion. Do not use
barriers as a way to output or synchronize unsupported classical payloads.

## Diagnose service failures without changing Guppy semantics

A known H2 service-side compilation bug rejected the equality-based selector
in the shot-seeded ansatz, reporting an LLVM `switch` absent from the submitted
bitcode. The responsible service transformation is unknown.
Ordered comparisons (`choice < 1`, `< 2`, `< 3`) preserved the mapping for choices
0–3 and passed the service check. This is a workaround for an observed compiler
failure, not a prohibition on Guppy `if`/`elif`. Recheck the original equality
selector on the matching syntax checker after the service fix; remove the
workaround once it is accepted. Recheck after compiler/source changes too.

For WASM calls, select `WasmPlatform.H2` explicitly in the Guppy module
configuration and attach the same binary when compiling/submitting. Follow the
[WASM guide](https://docs.quantinuum.com/guppy/h2/language-guide/wasm.html) for the installed
API. No end-to-end WASM example is supplied here.

Sources: [Guppy on H2 docs](https://docs.quantinuum.com/guppy/h2/),
[control flow](https://docs.quantinuum.com/guppy/h2/language-guide/guppy-features/control-flow-and-recursion.html),
[angles and quantum operations](https://docs.quantinuum.com/guppy/h2/language-guide/guppy-features/quantum-operations.html),
[arrays](https://docs.quantinuum.com/guppy/h2/language-guide/guppy-features/arrays.html),
[integers](https://docs.quantinuum.com/guppy/h2/language-guide/integers.html),
[collections](https://docs.quantinuum.com/guppy/h2/language-guide/collections-and-structs.html),
[result recording](https://docs.quantinuum.com/guppy/h2/language-guide/result-recording.html),
[support matrix](https://docs.quantinuum.com/guppy/h2/language-guide/support-matrix.html).
