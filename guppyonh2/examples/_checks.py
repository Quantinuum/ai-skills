"""Shared offline validation; no authentication, uploads, or submissions."""
import argparse
from pathlib import Path

from hugr_qir.hugr_to_qir import hugr_to_qir
from hugr_qir.output import OutputFormat


def check_program(program):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    program.check()
    package = program.compile()
    ir = hugr_to_qir(package, target='quantinuum-hardware',
                     validate_qir=True, output_format=OutputFormat.LLVM_IR)
    bitcode = hugr_to_qir(package, target='quantinuum-hardware',
                          validate_qir=True, output_format=OutputFormat.BITCODE)
    assert isinstance(ir, str) and 'define' in ir
    assert isinstance(bitcode, bytes) and bitcode.startswith(b'BC\xc0\xde')
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / 'program.hugr').write_bytes(package.to_bytes())
        (args.output_dir / 'program.ll').write_text(ir)
        (args.output_dir / 'program.bc').write_bytes(bitcode)
    print(f'Guppy/HUGR/QIR validated: {len(bitcode)} bitcode bytes')
    print('Offline compilation only. Check this exact bitcode on H2-2SC, H2-1SC, or Reimei-1SC via Nexus.')
    print('Syntax-checker results are dummy data; use authorized execution on the intended target for result checks.')
    return bitcode
