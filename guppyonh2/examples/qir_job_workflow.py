"""Compile once, syntax-check and execute the same Bell QIRRef, then retrieve.

Default: mocked SDK calls and synthetic results, with real offline compilation.
--job-id: retrieve an existing Bell job; no new uploads or submissions.
Live helpers require the account/project/device preflight described in the skill.
"""
import argparse
from collections import Counter
import math
from types import SimpleNamespace
from unittest.mock import create_autospec
from uuid import UUID, uuid4

import numpy as np
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import qubit, h, cx, measure
from hugr_qir.hugr_to_qir import to_qir_bytes
from pytket import Bit
from pytket.backends.backendresult import BackendResult
from pytket.utils.outcomearray import OutcomeArray
from qnexus.models.language import Language


@guppy
def bell() -> None:
    a, b = qubit(), qubit()
    h(a)
    cx(a, b)
    output('result_0', measure(a).read())
    output('result_1', measure(b).read())
    output('test', 15)


SYNTAX_CHECKERS = {
    'H2-1': 'H2-1SC',
    'H2-1E': 'H2-1SC',
    'H2-1SC': 'H2-1SC',
    'H2-2': 'H2-2SC',
    'H2-2E': 'H2-2SC',
    'H2-2SC': 'H2-2SC',
    'Reimei-1': 'Reimei-1SC',
    'Reimei-1E': 'Reimei-1SC',
    'Reimei-1SC': 'Reimei-1SC',
}


def syntax_checker_for(device):
    """Return the matching syntax checker for a supported H2 or Reimei target."""
    if not isinstance(device, str) or device not in SYNTAX_CHECKERS:
        raise ValueError('Provide a supported H2 or Reimei target')
    return SYNTAX_CHECKERS[device]


def upload_bell(sdk, *, project):
    """Compile/upload once within an authorized remote workflow."""
    if project is None:
        raise ValueError('An explicitly selected project is required')
    bell.check()
    bitcode = to_qir_bytes(bell.compile())
    program = sdk.qir.upload(qir=bitcode, name=f'guppy-h2-bell-{uuid4().hex[:12]}', project=project)
    print(f'Program reference: {program.id}', flush=True)
    return program


def submit_bell(sdk, program, *, project, device, shots, max_cost, confirmed=False):
    """Submit the existing QIRRef, without compilation or upload.

    Before billed execution, this exact reference must have passed the matching
    H2 or Reimei syntax checker; resolve access, quota and costs and approve the ceiling.
    """
    if not confirmed:
        raise PermissionError('Complete Nexus preflight and confirm this submission first')
    if project is None or not isinstance(device, str) or device not in SYNTAX_CHECKERS:
        raise ValueError('Provide an explicit project and supported H2 or Reimei target')
    if type(shots) is not int or shots <= 0 or not math.isfinite(max_cost) or max_cost < 0:
        raise ValueError('Positive shot count and finite nonnegative HQC ceiling required')
    options = {'noisy_simulation': False} if device.endswith('E') else {}
    job = sdk.start_execute_job(
        programs=[program], n_shots=[shots], project=project, language=Language.QIR,
        backend_config=sdk.QuantinuumConfig(device_name=device, **options),
        max_cost=max_cost, name=f'guppy-h2-bell-job-{uuid4().hex[:12]}',
    )
    print(f'Job reference: {job.id}', flush=True)
    return job


def retrieve_bell(sdk, job, *, expected_shots, timeout=300, program=None):
    """Wait boundedly and use the SDK's H2/Reimei QIR result conversion.

    Timeout/JobError propagates; retain the job ID and resume retrieval later.
    No retry submission occurs. program optionally verifies the expected input.
    """
    if type(expected_shots) is not int or expected_shots <= 0 or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError('Positive expected shot count and finite wait timeout required')
    sdk.jobs.wait_for(job, timeout=timeout)
    refs = list(sdk.jobs.results(job))
    if len(refs) != 1:
        raise ValueError('Select the expected program result explicitly')
    ref = refs[0]
    if program is not None and ref.get_input().id != program.id:
        raise ValueError('Result belongs to a different input program')
    device = ref.download_backend_info().device_name
    if not device.startswith(('H2-', 'Reimei-')) or device.endswith('SC'):
        raise ValueError('Expected H2 or Reimei execution results, not syntax-checker dummy data')
    decoded = ref.download_h2_qsysresult()
    rows = [dict(shot.entries) for shot in decoded.results]
    if len(rows) != expected_shots:
        error = ValueError(f'Expected {expected_shots} shots, got {len(rows)}; preserve partial results')
        error.decoded = decoded
        raise error
    for row in rows:
        if set(row) != {'result_0', 'result_1', 'test'}:
            raise ValueError('Unexpected Bell output tags')
        if type(row['result_0']) is not bool or type(row['result_1']) is not bool or type(row['test']) is not int:
            raise TypeError('Unexpected Bell output types')
    return rows


def synthetic_bell():
    names = ['result_0___BOOL', 'result_1___BOOL', 'test___INT']
    bits = [Bit(name, i) for name in names for i in range(64)]
    rows = [[(value >> i) & 1 for value in (b, b, 15) for i in range(64)] for b in (0, 1, 1, 0)]
    return BackendResult(c_bits=bits, shots=OutcomeArray.from_readouts(np.asarray(rows, dtype=np.uint8)))


def offline_demo():
    import qnexus as qnx
    from qnexus.models.references import ExecutionResultRef
    from unittest.mock import patch
    # Exercise the actual SDK converter with a mocked download; no remote calls.
    result = create_autospec(ExecutionResultRef, instance=True)
    result.download_result.return_value = synthetic_bell()
    result.download_h2_qsysresult.side_effect = lambda: ExecutionResultRef.download_h2_qsysresult(result)
    program = SimpleNamespace(id='offline-program')
    checker, execution = SimpleNamespace(id='offline-checker'), SimpleNamespace(id='offline-execution')
    sdk = SimpleNamespace(
        qir=SimpleNamespace(upload=create_autospec(qnx.qir.upload, return_value=program)),
        start_execute_job=create_autospec(qnx.start_execute_job, side_effect=[checker, execution]),
        QuantinuumConfig=qnx.QuantinuumConfig,
        jobs=SimpleNamespace(wait_for=create_autospec(qnx.jobs.wait_for),
                             results=create_autospec(qnx.jobs.results, return_value=[result])),
    )
    result.download_backend_info.return_value = SimpleNamespace(device_name='H2-2E')
    result.get_input.return_value = program
    project = SimpleNamespace(id='offline-project')
    with patch(__name__ + '.to_qir_bytes', wraps=to_qir_bytes) as compile_qir:
        uploaded = upload_bell(sdk, project=project)
        checked = submit_bell(
            sdk, uploaded, project=project, device=syntax_checker_for('H2-2E'),
            shots=4, max_cost=0, confirmed=True,
        )
        sdk.jobs.wait_for(checked, timeout=300)  # A failed checker raises before execution.
        job = submit_bell(sdk, uploaded, project=project, device='H2-2E', shots=4, max_cost=1, confirmed=True)
        rows = retrieve_bell(sdk, job, expected_shots=4, program=uploaded)
        compile_qir.assert_called_once()
    sdk.qir.upload.assert_called_once()
    calls = sdk.start_execute_job.call_args_list
    assert len(calls) == 2 and all(c.kwargs['programs'][0] is uploaded for c in calls)
    assert all(c.kwargs['language'] is Language.QIR for c in calls)
    assert counts(rows) == {(False, False): 2, (True, True): 2}
    print('PASS: compile/upload once; same QIRRef checked/executed; SDK conversion; no remote calls')
    return rows


def counts(rows):
    return dict(Counter((r['result_0'], r['result_1']) for r in rows))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job-id', type=UUID, help='Retrieve an existing Bell job without submission')
    parser.add_argument('--expected-shots', type=int)
    parser.add_argument('--timeout', type=float, default=300, help='Wait budget in seconds; resume with the same job ID on timeout')
    args = parser.parse_args(argv)
    if args.job_id:
        if not args.expected_shots or args.expected_shots < 1:
            parser.error('--job-id requires a positive --expected-shots')
        import qnexus as qnx
        if not qnx.auth.is_logged_in():
            parser.error('Authenticate interactively with qnexus first')
        job = qnx.jobs.get(id=args.job_id)
        rows = retrieve_bell(qnx, job, expected_shots=args.expected_shots, timeout=args.timeout)
    else:
        rows = offline_demo()
    print('Joint Boolean counts:', counts(rows))
    # Hardware fidelity is assessed separately; do not assert ideal correlations.


if __name__ == '__main__':
    main()
