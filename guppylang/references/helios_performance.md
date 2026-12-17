# Helios Hardware & Performance Reference

Guidance for writing Guppy that runs **efficiently on real Quantinuum Helios hardware**
(not just the emulator). Source:
[Helios performance maximization](https://docs.quantinuum.com/systems/trainings/helios/getting_started/helios_performance_maximization.html).

Linear-type correctness (see `ownership_and_linearity.md`) makes a program *compile*.
The patterns here make it *fast on hardware*. Apply them whenever the target is Helios.

## Hardware profile

- **98 qubits**, trapped-ion architecture.
- The runtime is a **real-time decision engine, not a static schedule**: gate scheduling,
  qubit transport, and reuse are decided dynamically as the program runs. How you
  *structure* the Guppy program therefore changes execution time.
- **Native gateset** (everything else is auto-decomposed by the compiler):
  - 1-qubit: `rxy` / `phased_x`, `rz`
  - 2-qubit: `zz_max` (and `zz_phase` for parameterized angles)
  - measurement / reset
- **Transport batching**: primitive (native-gate) operations execute in batches of up to
  **16 qubits** or **8 two-qubit gates** per layer. Circuits whose parallel 2-qubit-gate
  layers are a **multiple of eight** pack most efficiently.

## Automatic runtime optimizations (free — no code changes needed)

You don't implement these, but knowing they exist explains why some hand-optimizations
are unnecessary:

- **1-qubit gate squashing** — consecutive single-qubit rotations are combined during
  real-time execution (observed ~**50% reduction in Rxy count** for some programs).
- **Dynamic qubit allocation / reuse** — the runtime decides whether to initialize new
  qubits or reuse freed ones based on program structure.
- **Function calls are serialized**, but the **primitive operations inside them are
  parallelized** in groups of 16 qubits. Deeply nested function structures still execute
  their native ops in parallel.

## Pattern A — Deferred measurement (up to ~90% faster shots)

**Decouple issuing measurements from processing their results.** Request all
measurements first (collect them into an array), then handle the classical outcomes in a
separate loop. This lets the runtime parallelize the measurement primitives instead of
serializing measure→process→measure→process.

In v1 this pattern is native to the language: `measure()` returns a lazy `Measurement`
and only `.read()` blocks, so collecting measurements costs nothing until you read them.

The example below uses `measure_leaked(q)`, which is leakage-aware and returns a
`MaybeLeaked` exposing `.is_leaked()`, `.discard()`, and `.to_result()` (an
`Option[bool]`). If you don't need leakage detection, the whole pattern collapses to one
call: `collect_measurements(measure_array(qs))`.

### Before — each measure is immediately coupled to result processing

```python
from guppylang import guppy
from guppylang.std.builtins import comptime, array, output
from guppylang.std.qsystem.helios import measure_leaked, phased_x, zz_max
from guppylang.std.quantum import qubit, h, cx

N_QB = 16

@guppy
def deferred_1() -> None:
    qs = array(
    qubit()
    for _ in range(N_QB)
    )
    for i in range(comptime(N_QB // 2)):
        h(qs[i * 2])
        cx(qs[i * 2], qs[i * 2 + 1])

    for q in qs:
        m = measure_leaked(q)
        if m.is_leaked():
            m.discard()
            output("c", 2)
        else:
            output("c", m.to_result().unwrap())
```

### After — request all measurements, then process (recommended)

```python
@guppy
def deferred_2() -> None:
    qs = array(
        qubit()
        for _ in range(N_QB)
    )

    for i in range(comptime(N_QB // 2)):
        h(qs[i * 2])
        cx(qs[i * 2], qs[i * 2 + 1])

    measurements = array(
        measure_leaked(q) for q in qs
    )

    for m in measurements:
        if m.is_leaked():
            m.discard()
            output("c", 2)
        else:
            output("c", m.to_result().unwrap())
```

> Decoupling measurement requests from result calls enables better parallelization of
> primitive operations — up to **90% improvement in shot execution time**.

### Standard measurements without leakage detection

For independent measurements, the before-and-after example below compares immediate
`measure(q).read()` calls in an array comprehension (`read_inline`) with issuing all
measurements using `measure_array` before reading them with `collect_measurements`
(`read_deferred`). Both preserve the input array's order: qubits at even indices are
prepared in state 1, so each outputs `1010101010101010` under the `bits` tag.

Keep reads needed for feed-forward or early exit at the point where the decision
needs the bit; defer only reads that independent work can proceed without. This
example checks compilation and equivalent results, not hardware performance.

```python
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, measure, measure_array, qubit, x

N = 16

@guppy
def prepare() -> array[qubit, N]:
    qs = array(qubit() for _ in range(N))
    for i in range(N):
        if i % 2 == 0:
            x(qs[i])
    return qs

@guppy
def read_inline() -> None:
    qs = prepare()
    bits = array(measure(q).read() for q in qs)
    output("bits", bits)

@guppy
def read_deferred() -> None:
    qs = prepare()
    pending = measure_array(qs)
    output("bits", collect_measurements(pending))

if __name__ == "__main__":
    expected = "10" * (N // 2)
    for name, program in (
        ("read_inline", read_inline),
        ("read_deferred", read_deferred),
    ):
        program.compile()
        print(f"{name}: compiled to HUGR", flush=True)
        counts = (
            program.emulator(n_qubits=N)
            .stabilizer_sim()
            .with_shots(2)
            .run()
            .register_counts()
        )
        if counts != {"bits": {expected: 2}}:
            raise AssertionError(f"{name}: unexpected readout: {counts}")
        print(f"{name}: Selene returned {expected} in both shots")
```

## Pattern B — Barrier + reset (delayed initialization)

Ancilla qubits that are allocated early but used late sit idle and accumulate memory
decoherence. Insert a **`barrier`** across all relevant qubits, then **`reset`** the
ancillas *immediately before their first use*. This delays their effective
initialization and minimizes idle exposure.

```python
from guppylang import guppy
from guppylang.std.quantum import collect_measurements, measure_array, qubit, reset
from guppylang.std.qsystem.helios import zz_max
from guppylang.std.builtins import array, comptime, output
from guppylang.std.platform import barrier  # moved out of builtins in v1

N_QB = 16
N_QA = 4
N_LOOPS = 20

@guppy
def even_layer(
    qs: array[qubit, N_QB]
) -> None:
    for i in range(N_QB):
        if i % 2:
            continue
        zz_max(qs[i], qs[i + 1])

@guppy
def odd_layer(
    qs: array[qubit, N_QB]
) -> None:
    for i in range(comptime(N_QB-1)):
        if not i % 2:
            continue
        zz_max(qs[i], qs[i + 1])

@guppy
def ancilla_layer(
    qs: array[qubit, N_QB],
    qa: array[qubit, N_QA]
) -> None:
    for i in range(N_QA):
        zz_max(qs[2*i], qa[i])

@guppy
def main1() -> None:
    qs = array(
        qubit() for _ in range(N_QB)
    )
    qa = array(
        qubit() for _ in range(N_QA)
    )

    for _ in range(N_LOOPS):
        even_layer(qs)
        odd_layer(qs)

    barrier(qs, qa)

    for i in range(N_QA):
        reset(qa[i])

    ancilla_layer(qs, qa)

    output("a", collect_measurements(measure_array(qa)))
    output("c", collect_measurements(measure_array(qs)))
```

**Key insight:** `barrier(qs, qa)` is a scheduling boundary; the `reset(qa[i])` calls
right after it initialize the ancillas just before `ancilla_layer` uses them.

## Pattern C — Loop reordering (~25% faster shots)

When applying the same gate repeatedly across many qubit pairs, make the **iteration
count the outer loop** and the **qubit-pairs the inner loop**. This exposes cross-pair
parallelism per layer instead of serializing all iterations on one pair before moving on.

### Suboptimal — all iterations on a pair before the next pair

```python
from guppylang import guppy
from guppylang.std.builtins import comptime, array, output
from guppylang.std.quantum import collect_measurements, measure_array, qubit, cx

N_LOOPS = 200
N_QB = 36

@guppy
def loop_ordering1() -> None:
    qs = array(
        qubit() for _ in range(N_QB)
    )

    # Apply 200 CX gates on each pair sequentially
    for i in range(comptime(N_QB // 2)):
        for _ in range(N_LOOPS):
            cx(qs[i * 2], qs[i * 2 + 1])

    output("c", collect_measurements(measure_array(qs)))
```

### Optimized — one gate on every pair per iteration (recommended)

```python
@guppy
def loop_ordering2() -> None:
    qs = array(
        qubit()
        for _ in range(N_QB)
    )

    # Apply one CX gate on each pair per iteration to enable parallelization across pairs
    for _ in range(N_LOOPS):
        for i in range(comptime(N_QB // 2)):
            cx(qs[i * 2], qs[i * 2 + 1])
    output("c", collect_measurements(measure_array(qs)))
```

> Swapping the loop order enables ~**25% improvement in shot execution time**.

## Pattern D — Safe qubit allocation with `maybe_qubit()`

On real hardware, allocation can fail (resource exhaustion). Use
`maybe_qubit()`, which returns `Option[qubit]`, and handle failure explicitly — typically
with `panic()`.

```python
from guppylang import guppy
from guppylang.std.quantum import qubit, maybe_qubit, h, measure
from guppylang.std.builtins import output, panic

@guppy
def main() -> None:
    q0 = qubit()
    mq = maybe_qubit()

    if mq.is_nothing():
        panic("No more qubits available to allocate.")

    q = mq.unwrap()

    h(q)
    m = measure(q).read()
    h(q0)
    c = measure(q0).read()

    output("m", m)
    output("c", c)
```

## `panic` vs `exit` — early termination semantics

| Function | Scope | Use for |
|----------|-------|---------|
| `panic(msg)` | Terminates the **entire program** — all remaining shots stop | Unexpected fatal errors (e.g. allocation failure) |
| `exit(msg)`  | Terminates **only the current shot**; execution continues to the next shot, program still succeeds overall | Postselection / retry logic (discard this shot, try again) |

Both come from `guppylang.std.builtins`. See also Pattern 6 in `patterns.md` for `exit`
used in postselection.

## Quick checklist for Helios-targeted programs

- [ ] Collect measurements into an array, process results afterward (Pattern A) — in v1,
      keep `Measurement` handles around and call `.read()` late, or use
      `collect_measurements(...)`.
- [ ] Import `barrier` from `guppylang.std.platform`, not `guppylang.std.builtins`.
- [ ] Delay ancilla init with `barrier(...)` + `reset(...)` right before first use (Pattern B).
- [ ] Put the repetition count as the outer loop, qubit-pairs inner (Pattern C).
- [ ] Allocate with `maybe_qubit()` and `panic()` on failure when robustness matters (Pattern D).
- [ ] Prefer native gates (`rxy`/`phased_x`, `rz`, `zz_max`) — non-native gates decompose.
- [ ] Aim for parallel 2-qubit layers in multiples of eight; stay within the 98-qubit budget.
- [ ] Use `panic` for fatal errors, `exit` for postselection.
