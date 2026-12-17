# Interop: Loading pytket and Qiskit Circuits into Guppy

Official guides:
- https://docs.quantinuum.com/guppy/migration_guide.html (Migrating to Guppy from pytket)
- https://docs.quantinuum.com/guppy/faqs.html (Qiskit interoperability)

Runnable version of everything here: `../examples/12_pytket_qiskit_interop.py`.

`pytket` ships as a guppylang dependency, so `guppy.load_pytket` is always available.
Qiskit conversion needs the separate `pytket-qiskit` package.

---

## The mental model

pytket and Qiskit build circuits **imperatively** — you append operations to a DAG and
hand the whole object to a backend. Guppy is a **compiled language** with ownership
rules and real classical control flow. `load_pytket` bridges the two: it turns a finished
circuit into a callable Guppy function that you invoke from Guppy code, which then owns
measurement, control flow, and result recording.

Convert a circuit when you already have one. Keep loaded circuits as feedforward-free
gate blocks, and write loops, measurement, and measurement-conditioned control flow in
Guppy around them.

> **Do not load a pytket circuit containing classical feedforward.** `load_pytket` may
> accept it and the resulting Guppy program may pass `.check()`, but emulation can abort
> the entire Python process with a TKET assertion (SIGABRT / exit code 134). This is not
> a catchable Python exception. Remove the conditioned operations and express that
> control flow in Guppy instead.

---

## pytket → Guppy

```python
from guppylang import guppy
from guppylang.std.builtins import array, output
from guppylang.std.quantum import collect_measurements, measure_array, qubit
from pytket import Circuit

bell_circ = Circuit(2)
bell_circ.H(0)
bell_circ.CX(0, 1)

bell_func = guppy.load_pytket("bell_func", bell_circ)

@guppy
def run_bell() -> None:
    qs = array(qubit() for _ in range(2))
    bell_func(qs)
    output("bell", collect_measurements(measure_array(qs)))
```

`load_pytket(name, circuit, *, use_arrays=True)`:

- **`use_arrays=True` (default)** — the generated function takes one `array[qubit, n]`
  per circuit register. This is usually what you want.
- **`use_arrays=False`** — the function takes individual `qubit` arguments:

  ```python
  bell_func_args = guppy.load_pytket("bell_func_args", bell_circ, use_arrays=False)

  @guppy
  def run_bell_args() -> None:
      qs = array(qubit() for _ in range(2))
      bell_func_args(qs[0], qs[1])
      output("bell_args", collect_measurements(measure_array(qs)))
  ```

Qubits are **borrowed** by the loaded function, so they are still yours to measure
afterwards.

### Leave measurement to Guppy

Strip terminal measurements from the source circuit and measure in Guppy instead. That
keeps the classical outcome in Guppy's type system, where `output()` and feedforward can
use it.

---

## Unsupported operations

Anything Guppy has no native lowering for loads as an **opaque** operation. It will
compile, but it cannot run on the emulator or hardware. Flatten and rebase before
loading:

```python
from pytket import OpType
from pytket.passes import AutoRebase, DecomposeBoxes

DecomposeBoxes().apply(circ)                              # flatten CircBox etc.
AutoRebase({OpType.H, OpType.Rz, OpType.CX}).apply(circ)  # rebase to a known gateset

func = guppy.load_pytket("func", circ)
```

**Watch the simulator you then pick.** Rebasing onto `{H, Rz, CX}` can introduce
non-Clifford `Rz` angles; `stabilizer_sim()` rejects those with
"not representable in stabiliser form". Use the default statevector simulator for
circuits that are not pure Clifford.

---

## Performance caveat

Loaded circuits are inlined as a flat gate sequence and **do not benefit from Guppy's
loop compression**. Loading a circuit with very many gates can blow up the compiled
program. For large repetitive subroutines, rewrite the structure in Guppy (a `for` loop
over gates compiles far smaller) and reserve `load_pytket` for genuinely irregular
blocks.

Guppy's default optimizer performs classical normalization and quantum cleanup, but it
is not a substitute for a deliberate device-aware circuit optimization pipeline. If you
want specific circuit-level transformations, run pytket's passes on the circuit first,
then load the optimized result.

---

## Qiskit → Guppy

There is **no direct Qiskit loader**. The supported path is Qiskit → pytket → Guppy:

```bash
pip install pytket-qiskit
```

```python
from qiskit import QuantumCircuit
from pytket.extensions.qiskit import qiskit_to_tk

qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
# Do NOT call qc.measure_all() — let Guppy own measurement.

tk_circ = qiskit_to_tk(qc)
DecomposeBoxes().apply(tk_circ)
AutoRebase({OpType.H, OpType.Rz, OpType.CX}).apply(tk_circ)

qiskit_func = guppy.load_pytket("qiskit_func", tk_circ)

@guppy
def run_qiskit() -> None:
    qs = array(qubit() for _ in range(2))
    qiskit_func(qs)
    output("qiskit_bell", collect_measurements(measure_array(qs)))
```

Qiskit circuits carrying classical registers and measurements convert less cleanly, which
is the practical reason to drop terminal measurements before converting.

`pytket-qiskit` also goes the other way (`tk_to_qiskit`) if you need to hand a circuit
back to Qiskit tooling.

---

## Checklist

- [ ] Terminal measurements removed from the source circuit; Guppy measures instead.
- [ ] Classical feedforward/conditioned operations removed; Guppy owns that control flow.
- [ ] `DecomposeBoxes()` applied if the circuit contains boxes.
- [ ] `AutoRebase({...})` applied to reach a Guppy-supported gateset.
- [ ] Simulator matches the gateset (non-Clifford ⇒ not `stabilizer_sim()`).
- [ ] Large repetitive circuits rewritten in Guppy rather than loaded.
- [ ] Register arity matches the Guppy call signature (`use_arrays` choice).
