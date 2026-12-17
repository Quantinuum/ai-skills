# RNG and shot-dependent Guppy programs

## Select a gate from a platform RNG draw

Create one `RNG` context, draw bounded integers and consume it with `.discard()`.
Keep runtime decisions inside pure Guppy functions and quantum operands fixed:

```python
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.qsystem.random import RNG
from guppylang.std.quantum import qubit, x, measure

@guppy
def main() -> None:
    rng = RNG(11)
    choice = rng.random_int_bounded(4)
    rng.discard()
    q = qubit()
    if choice == 1 or choice == 3:
        x(q)
    output("choice", choice)
    output("bit", measure(q).read())
```

`choice` is in `[0, 4)` and the ideal measured bit equals its parity. This selects
a gate on `q`, not a runtime qubit index. Use positive bounds below `2**31`.
[hardware_rng.py](../examples/hardware_rng.py) also records `random_int()`.

`hugr-qir` 0.4.2 zero-extends raw H2 QIR draws from 32 to 64 bits. A word such as
`0x80000000` becomes 2147483648, despite Guppy's signed `random_int()` contract. Inspect installed lowering before using a
sign-dependent branch; host conversion cannot repair a branch already executed.
Preserve the recorded integer during retrieval. Prefer bounded nonnegative
draws for a finite gate menu. This is an observed version-specific discrepancy,
not the intended signed API contract. Track the fix in
[hugr-qir #415](https://github.com/Quantinuum/hugr-qir/issues/415); after upgrading,
inspect lowering and revalidate sign-dependent code before removing this caveat.

Do not assume a fixed seed yields identical draws across shots. Do not assert
stream repetition, independence or entropy without a documented runtime
contract and appropriate tests. Multiple platform RNG objects need not
represent independent streams. Use one live context at a time unless separately
validated.

## Seed a fixed ansatz from the shot number

In a pure Guppy entrypoint, derive the seed and record the choices:

```python
shot = get_current_shot()
seed = shot + 11
rng = RNG(seed)
choice0 = rng.random_int_bounded(4)
choice1 = rng.random_int_bounded(4)
rng.discard()
```

Import `get_current_shot` from `guppylang.std.qsystem.utils`. The complete
[shot_seeded_ansatz.py](../examples/shot_seeded_ansatz.py) passes each integer to
this pure Guppy helper:

```python
@guppy
def selected_rx(q: qubit, choice: int) -> None:
    if choice < 1:
        phased_x(q, angle(1.0 / 4.0), angle(0.0))
    elif choice < 2:
        phased_x(q, angle(2.0 / 4.0), angle(0.0))
    elif choice < 3:
        phased_x(q, angle(3.0 / 4.0), angle(0.0))
    else:
        phased_x(q, angle(4.0 / 4.0), angle(0.0))
```

`phased_x` is imported from `guppylang.std.qsystem`; phase zero implements RX.
The four half-turn angles represent pi/4, pi/2, 3pi/4 and pi radians. The program
applies two selected RX gates, a fixed ZZ(pi/4) gate, two fixed RX(pi/2) gates,
then measurements. Gate operands and the logical ansatz remain fixed.

Output `shot`, `seed`, `choice0`, `choice1`, `bit0`, `bit1`. Group retrieved shots
by the integer pair; compute radians on the host if needed. Distinct shot seeds
do not guarantee distinct choices: a 16-pair menu naturally repeats. Retain the
reported shot index and original result order rather than assuming zero-based
numbering across jobs or batches. [shot_dependent.py](../examples/shot_dependent.py)
shows a deterministic parity pattern using the same shot counter.

For decoded shot dictionaries, call `verify_shots(rows)` from the ansatz example.
It checks seed/range invariants and pooled measurement moments against a host
matrix model. This smoke check does not certify RNG quality or every conditional
distribution; the chosen readout also cannot distinguish the sign of ZZ.

## Use Guppy PCG when an explicit local generator is intended

```python
from guppylang.std.builtins import nat
from guppylang.std.random import seeded_pcg32

rng = seeded_pcg32(nat(7))
bounded = rng.next_int_bounded(nat(6))
raw = rng.next_int()
```

Use this inside a pure Guppy function. Unlike platform RNG, PCG owns explicit
local state and needs no platform `.discard()`. The fixed-seed
[native_pcg_rng.py](../examples/native_pcg_rng.py) also measures a zero-state
probe because the H2 syntax checker rejected a measurement-free program.
Fixed-seed PCG can constant-fold; that is not evidence that runtime-seeded
rejection-sampling loops can compile. Check complete QIR conversion for the
chosen seed/bound; do not substitute modulo reduction without evaluating bias.

The [advance probe](../examples/hardware_rng_advance.py) distinguishes a known
`RandomAdvance` lowering rejection in `hugr-qir` 0.4.2 from successful conversion.
Do not submit a known-rejected program. APIs such as shuffle and platform
random float/angle generation are not demonstrated as H2-compatible here.

Sources: [Guppy on H2 docs](https://docs.quantinuum.com/guppy/h2/),
[official RNG and shot examples](https://docs.quantinuum.com/guppy/h2/examples/quantinuum-hardware-only.html).
