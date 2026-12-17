"""Mocked unit tests for H2 and Reimei QIR workflow helpers."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import create_autospec

import pytest
import qnexus as qnx
from qnexus.models.language import Language
from qnexus.models.references import ExecutionResultRef


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / "examples" / "qir_job_workflow.py"
_SPEC = importlib.util.spec_from_file_location("qir_job_workflow", WORKFLOW_PATH)
assert _SPEC is not None and _SPEC.loader is not None
wf = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(wf)


def _mock_sdk(execution_device: str):
    result = create_autospec(ExecutionResultRef, instance=True)
    result.download_result.return_value = wf.synthetic_bell()
    result.download_h2_qsysresult.side_effect = (
        lambda: ExecutionResultRef.download_h2_qsysresult(result)
    )
    program = SimpleNamespace(id="mock-program")
    checker_job = SimpleNamespace(id="mock-checker-job")
    exec_job = SimpleNamespace(id="mock-exec-job")
    result.download_backend_info.return_value = SimpleNamespace(
        device_name=execution_device
    )
    result.get_input.return_value = program
    sdk = SimpleNamespace(
        qir=SimpleNamespace(
            upload=create_autospec(qnx.qir.upload, return_value=program)
        ),
        start_execute_job=create_autospec(
            qnx.start_execute_job, side_effect=[checker_job, exec_job]
        ),
        QuantinuumConfig=qnx.QuantinuumConfig,
        jobs=SimpleNamespace(
            wait_for=create_autospec(qnx.jobs.wait_for),
            results=create_autospec(qnx.jobs.results, return_value=[result]),
        ),
    )
    return sdk, result


@pytest.mark.parametrize(
    ("target", "expected_checker"),
    [
        ("H2-1", "H2-1SC"),
        ("H2-1E", "H2-1SC"),
        ("H2-1SC", "H2-1SC"),
        ("H2-2", "H2-2SC"),
        ("H2-2E", "H2-2SC"),
        ("H2-2SC", "H2-2SC"),
        ("Reimei-1", "Reimei-1SC"),
        ("Reimei-1E", "Reimei-1SC"),
        ("Reimei-1SC", "Reimei-1SC"),
    ],
)
def test_syntax_checker_for_supported_targets(target: str, expected_checker: str) -> None:
    assert wf.syntax_checker_for(target) == expected_checker


@pytest.mark.parametrize("bad_target", ["Helios-1", "Helios-1SC", "Qulacs", "", None])
def test_syntax_checker_for_rejects_unsupported_targets(bad_target) -> None:
    with pytest.raises(ValueError, match="H2 or Reimei"):
        wf.syntax_checker_for(bad_target)


@pytest.mark.parametrize("target", ["Reimei-1E", "Reimei-1"])
def test_reimei_end_to_end_mocked_workflow(target: str) -> None:
    sdk, _ = _mock_sdk(target)
    project = SimpleNamespace(id="mock-project")

    uploaded = wf.upload_bell(sdk, project=project)
    checker_device = wf.syntax_checker_for(target)
    assert checker_device == "Reimei-1SC"

    checked = wf.submit_bell(
        sdk,
        uploaded,
        project=project,
        device=checker_device,
        shots=4,
        max_cost=0,
        confirmed=True,
    )
    sdk.jobs.wait_for(checked, timeout=300)

    job = wf.submit_bell(
        sdk,
        uploaded,
        project=project,
        device=target,
        shots=4,
        max_cost=2.5,
        confirmed=True,
    )
    rows = wf.retrieve_bell(sdk, job, expected_shots=4, program=uploaded)

    sdk.qir.upload.assert_called_once()
    calls = sdk.start_execute_job.call_args_list
    assert len(calls) == 2
    assert calls[0].kwargs["backend_config"].device_name == "Reimei-1SC"
    assert calls[1].kwargs["backend_config"].device_name == target
    assert all(c.kwargs["language"] is Language.QIR for c in calls)
    if target.endswith("E"):
        assert calls[1].kwargs["backend_config"].noisy_simulation is False
    else:
        assert calls[1].kwargs["backend_config"].targets_hardware_device() is True
    assert wf.counts(rows) == {(False, False): 2, (True, True): 2}


@pytest.mark.parametrize("bad_device", ["Helios-1", "Helios-1E", "Helios-1SC", None])
def test_submit_bell_rejects_non_h2_reimei_targets(bad_device) -> None:
    sdk, _ = _mock_sdk("H2-1E")
    project = SimpleNamespace(id="mock-project")
    program = SimpleNamespace(id="mock-program")
    with pytest.raises(ValueError, match="H2 or Reimei"):
        wf.submit_bell(
            sdk,
            program,
            project=project,
            device=bad_device,
            shots=4,
            max_cost=1,
            confirmed=True,
        )


@pytest.mark.parametrize(
    "rejected_device",
    ["H2-1SC", "H2-2SC", "Reimei-1SC", "Helios-1", "Helios-1E"],
)
def test_retrieve_bell_rejects_syntax_checkers_and_other_generations(
    rejected_device: str,
) -> None:
    sdk, _ = _mock_sdk(rejected_device)
    job = SimpleNamespace(id="mock-job")
    program = SimpleNamespace(id="mock-program")
    with pytest.raises(ValueError, match="Expected H2 or Reimei execution results"):
        wf.retrieve_bell(sdk, job, expected_shots=4, program=program)
