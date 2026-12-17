# Compile a Guppy program to H2 or Reimei QIR

Install the Nexus Developer Platform v26.2 dependencies in a fresh CPython
3.12–3.14 (`>=3.12, <3.15`) environment (Python 3.14 is not supported on Intel
macOS or `x86_64` Rosetta on Apple Silicon):

```bash
python3.13 -m venv /tmp/guppyonh2-env
/tmp/guppyonh2-env/bin/python -m pip install --upgrade -r guppyonh2/requirements.txt
/tmp/guppyonh2-env/bin/python -m pip freeze
```

`guppyonh2/requirements.txt` pins `quantinuum-nexus~=26.2.0` (which provides
compatible `guppylang 1.2.x`, `hugr-qir 0.4.x`, `quantinuum-qircheck 0.9.x`,
`pytket 2.18.x`, and `qnexus 0.52.x`) plus `numpy`.

## Compile and export

Save Guppy functions in a Python file so their source is available to the
compiler. For the bundled Bell program, run this code with
`guppyonh2/examples` on the Python import path:

```python
from pathlib import Path
from qir_job_workflow import bell
from hugr_qir.hugr_to_qir import hugr_to_qir
from hugr_qir.output import OutputFormat

bell.check()
package = bell.compile()
bitcode = hugr_to_qir(
    package,
    target="quantinuum-hardware",
    validate_qir=True,
    output_format=OutputFormat.BITCODE,
)
ir = hugr_to_qir(
    package,
    target="quantinuum-hardware",
    validate_qir=True,
    output_format=OutputFormat.LLVM_IR,
)
Path("/tmp/bell.bc").write_bytes(bitcode)
Path("/tmp/bell.ll").write_text(ir)
```

`bell.compile()` returns a HUGR package; `hugr_to_qir` compiles that package.
`target="quantinuum-hardware"` selects hardware-compatible lowering, not a
particular Nexus device. Choose H2-1 or H2-2 (or Reimei-1) when submitting on Nexus.
`validate_qir=True` runs `quantinuum-qircheck`; disabling it does not repair a
compilation failure. Use `validate_hugr=True` for additional lowering diagnostics.

The examples share [_checks.py](../examples/_checks.py). To export the separate
four-qubit Z/X Bell example through the CLI, run:

```bash
python guppyonh2/examples/bell_zx.py --output-dir /tmp/guppy-h2-export
hugr-qir /tmp/guppy-h2-export/program.hugr -f llvm-ir -o /tmp/guppy-h2-export/cli.ll
hugr-qir /tmp/guppy-h2-export/program.hugr -f bitcode -o /tmp/guppy-h2-export/cli.bc
```

| Output format | Python type | Use |
|---|---|---|
| `OutputFormat.BITCODE` | `bytes` | Upload to Nexus or write a binary file |
| `OutputFormat.LLVM_IR` | `str` | Inspect instructions and compiler errors |
| `OutputFormat.BASE64` | `str` | Only interfaces requiring base64 |

Python defaults to BASE64; choose BITCODE explicitly for Nexus. Do not encode
IR text or base64 as UTF-8 and treat it as bitcode. `to_qir_bytes(package)` is a
convenience wrapper; use `hugr_to_qir` when specifying conversion options.

## Check acceptance on H2 or Reimei

After successful conversion, use [the Nexus workflow](submission_results.md)
to submit the exact bitcode to `H2-2SC`, `H2-1SC`, or `Reimei-1SC`, matching the
intended target. Local compilation is not proof of service acceptance.
Syntax-checker results are dummy data; mathematical correctness needs actual
authorized H2 or Reimei execution.

When conversion fails, retain the compiler error and minimize the Guppy
program. Check the [Guppy constraints](h2_constraints.md). Do not bypass failures
with `target="native"`. The checked stable compiler limits output to 56 qubits;
confirm the installed compiler and live device capacity for the requested job.

## Sources and versions

The distribution is `hugr-qir`; its import package is `hugr_qir`. Inspect
`hugr-qir --help` and installed versions: upstream documentation may describe
features newer than a stable wheel.

Sources: [Guppy on H2 docs](https://docs.quantinuum.com/guppy/h2/),
[Python API](https://docs.quantinuum.com/guppy/h2/python-api.html),
[CLI](https://docs.quantinuum.com/guppy/h2/cli.html).
