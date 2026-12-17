# Arbitrary Rz rotations: comparator decomposition before Steane encoding

Applies to guppyft 0.7.2 (`quantinuum-nexus~=26.2.0`). Example: [06_rz_decomposition.py](../examples/06_rz_decomposition.py).

Steane encoding accepts Clifford+T only. A program containing `rz` raises
`UncompilableError: Error encoding \`tket.quantum.Rz\` at node ... Operation not yet
supported during encoding.` To fix this, rewrite every Rz into Clifford + Toffoli +
repeat-until-success with `ComparatorRzDecomposer`, then rewrite every Toffoli into
Clifford+T with `ToffoliDecomposer`. The result encodes normally.

> **Cost warning (from the docs):** comparator synthesis + Steane encoding expands even
> one Rz into thousands of physical 2q gates (example 06 goes from 2q-depth 32 to 1139). On
> Helios it is likely to time out. Use this workflow to study fault-tolerant resource
> costs, not as a near-term hardware recipe. Ask before submitting such jobs to Nexus.

## Recipe

```python
from guppyft.decompose import ComparatorRzDecomposer, ToffoliDecomposer
from guppyft.code.steane.encode import SteaneBuilder

pkg = my_prog.with_minimal_opt().compile()              # see "Gotchas" below
rz_dec = ComparatorRzDecomposer(epsilon=0.1, max_attempts=15)
rz_dec.then(ToffoliDecomposer()).run(pkg.modules[0], inplace=True)

n_anc = rz_dec.n_ancillas()                             # 2*ceil(log2(1/epsilon)); 8 at 0.1
steane = SteaneBuilder.new(n_blocks=n_anc + 2).build()  # 1 data qubit + ancillas + magic workspace
steane.check_may_encode(pkg)                            # now passes
res = (steane.emulator(pkg, n_qubits=7 * (n_anc + 2) + 3)   # 73 at epsilon=0.1
       .with_simulator(Coinflip(bias=0.0)).run())
```

- `ComparatorRzDecomposer(epsilon=..., max_attempts=...)` (keyword-only) is a frozen
  dataclass and a hugr `ComposablePass`. It replaces only `tket.quantum.Rz`, with
  static **or runtime** angles (such as `RNG.random_angle()` or a value computed from
  measurements).
- `epsilon` is the angle-approximation tolerance. The pass uses
  `n_ancillas() = 2⌈log₂(1/ε)⌉` ancillas (ε=0.1 → 8, ε=0.01 → 14).
- Each attempt succeeds with probability > 1/2 (noiseless). A shot with g Rz gates
  completes with probability > (1 − 0.5^max_attempts)^g. If any Rz runs out of attempts,
  the shot ends with result key `exit: Comparator-based Rz decomposition ran out of
  attempts.`
- **Always** follow it with `ToffoliDecomposer()`. Without it, the Toffolis remain and
  encoding fails on `tket.quantum.Toffoli`. Each Toffoli becomes 7 T/Tdg + 6 CX + 2 H,
  and each T is a magic-state injection.
- Both passes mutate `pkg.modules[0]` in place with `inplace=True`. Run them once, on
  a fresh `compile()` result.

## Sizing and simulation

| Quantity | Value |
|---|---|
| unencoded qubits | peak program qubits + `n_anc` (ancillas are allocated per Rz and freed afterwards); 9 for one qubit at ε=0.1 |
| `n_blocks` | peak program qubits + `n_anc` + 1 magic-state workspace block (10 in example 06) |
| `n_qubits` (default factories) | `7 * n_blocks + 3` flag ancillas (73 in example 06; docs value) |

- Encoded programs have T gates, so Stim cannot run them, and 73 qubits is far beyond
  statevector. Use **`Coinflip(bias=0.0)`**: it forces every measurement to 0, which
  selects the RUS success branch and makes every factory preparation succeed. Use it
  for control flow, depth and resource counts (attach a `CircuitExtractor`); it does
  not check correctness.
- To check correctness, statevector-simulate the **unencoded** decomposed program
  (`EmulatorBuilder().build(pkg, n_qubits=1 + n_anc).statevector_sim()`).

## Gotchas

- **Default compile may hide Rz.** Guppy's default optimisation squashes adjacent
  `rz(t); rz(-t)`, so a test program can pass `check_may_encode` without
  decomposition. Use `fn.with_minimal_opt().compile()` when you want each Rz kept (and
  decomposed) as written.
- **Only `Rz` is decomposed.** `rx`, `ry`, `crz` and so on stay and fail encoding.
  Rewrite them first: `rx(q, θ)` → `h(q); rz(q, θ); h(q)`, and `ry(q, θ)` →
  `sdg(q); h(q); rz(q, θ); h(q); s(q)` (equal up to global phase).
- Angles are `guppylang.std.angles.angle` (half-turns); `angle(0.1)` is 0.1π rad.
- The decomposition duplicates guppyalgos' `comparator_based_rz` (arXiv:2404.05618).
  For the algorithm itself, other synthesis methods and building Rz into larger
  algorithms, use the guppyalgos skill.
