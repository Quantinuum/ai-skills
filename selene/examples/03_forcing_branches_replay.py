"""Deterministically exercising measurement-dependent branches.

ClassicalReplay: scripted measurement outcomes, NO quantum simulation --
the debugger for control flow. QuantumReplay: same scripting, but gates are
really applied and outcomes forced by postselection.

Requires: pip install -r selene/requirements.txt
"""

from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import h, measure, qubit


@guppy
def cascade() -> None:
    # Branch structure depends on mid-circuit measurements: 0, 10, 110, 111
    q0 = qubit()
    h(q0)
    c0 = measure(q0).read()
    output("c0", c0)
    if c0:
        q1 = qubit()
        h(q1)
        c1 = measure(q1).read()
        output("c1", c1)
        if c1:
            q2 = qubit()
            h(q2)
            c2 = measure(q2).read()
            output("c2", c2)


from hugr.qsystem.result import QsysResult
from selene_sim import ClassicalReplay, Quest, QuantumReplay, build

runner = build(cascade.compile())

# One inner list per shot, outcomes in program measurement order.
# Each list must exactly match the measurements its branch path reaches.
measurements = [
    [False],              # shot 0: stop after c0
    [True, False],        # shot 1: reach the c1 branch
    [True, True, True],   # shot 2: deepest branch
]

shots = QsysResult(
    runner.run_shots(
        ClassicalReplay(measurements=measurements),
        n_qubits=3,
        n_shots=3,  # must match the number of prescribed shots
    )
)
for i, shot in enumerate(shots.results):
    print(f"classical replay shot {i}: {shot.entries}")

# QuantumReplay wraps a real simulator; forced outcomes are postselected so the
# quantum state stays consistent. After the list runs out, behaviour follows
# resume_with_measurement (True -> normal simulated measurement).
qr = QsysResult(
    runner.run_shots(
        QuantumReplay(
            simulator=Quest(),
            measurements=[[True, True, True]],
            resume_with_measurement=True,
        ),
        n_qubits=3,
        n_shots=1,
    )
)
print("quantum replay:", qr.results[0].entries)
