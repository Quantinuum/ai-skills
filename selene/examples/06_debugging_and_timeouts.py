"""Debugging runs: exit() vs panic(), catching per-shot errors, timeouts,
and inspecting the statevector with state_output + Quest.

Requires: pip install -r selene/requirements.txt
"""

import datetime

from guppylang import guppy
from guppylang.std.builtins import exit, output
from guppylang.std.debug import state_output
from guppylang.std.quantum import cx, h, measure, qubit


@guppy
def postselecting() -> None:
    # exit() ends ONLY this shot; later shots still run.
    # panic() would abort the whole batch instead.
    q = qubit()
    h(q)
    m = measure(q).read()
    if m:
        exit("postselected: got 1", 42)
    output("m", m)


from hugr.qsystem.result import QsysShot
from selene_sim import Quest, build
from selene_sim.result_handling.parse_shot import postprocess_unparsed_stream

runner = build(postselecting.compile())

# --- Catch per-shot errors without crashing the batch ------------------------
# parse_results=False yields the raw tagged stream; postprocess_unparsed_stream
# separates completed shots from the first fatal exception (if any).
raw = runner.run_shots(
    Quest(random_seed=3),
    n_qubits=1,
    n_shots=10,
    parse_results=False,
    timeout=datetime.timedelta(seconds=30),  # whole-run guard; float seconds also OK
)
results, exception = postprocess_unparsed_stream(raw)
print(f"{len(results)} shots, exception: {exception!r}")
for shot in results[:4]:
    # raw tags: ('USER:BOOL:m', 0); exit() shots end with ('EXIT:INT:msg', code)
    print("  ", shot)

# A hanging program (e.g. `while True` that can never exit) is caught the same
# way: the run raises SeleneTimeoutError -- or postprocess_unparsed_stream
# returns it -- and completed shots remain available.

# --- Inspect the statevector (Quest only) ------------------------------------
@guppy
def bell_debug() -> None:
    q0, q1 = qubit(), qubit()
    h(q0)
    cx(q0, q1)
    state_output("bell", q0, q1)  # tag the state; does not consume qubits
    output("a", measure(q0).read())
    output("b", measure(q1).read())


runner2 = build(bell_debug.compile())
shot = QsysShot(runner2.run(Quest(random_seed=1), n_qubits=2))
states = Quest.extract_states_dict(shot.entries)
bell = states["bell"]
print("\nDirac notation:", bell.get_dirac_notation())
print("distribution :", bell.get_state_vector_distribution())
print("global state :", bell.get_global_state())
