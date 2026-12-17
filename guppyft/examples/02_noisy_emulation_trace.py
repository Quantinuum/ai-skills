"""Noisy emulation and physical-circuit statistics of a Steane-encoded program.

Encodes a Bell-pair program, runs it with a depolarizing error model, and uses Selene's
`CircuitExtractor` event hook to compare the depth / two-qubit depth / measurement count
of the unencoded and encoded programs.

Requires: pip install -r guppyft/requirements.txt  (Python 3.12+)
"""

from guppylang import guppy
from guppylang.emulator import EmulatorBuilder
from guppylang.std import quantum as qlib
from guppylang.std.platform import output
from selene_sim.backends.bundled_error_models import DepolarizingErrorModel
from selene_sim.backends.bundled_simulators import Stim
from selene_sim.event_hooks.instruction_log import CircuitExtractor

from guppyft.code.steane.encode import SteaneBuilder


@guppy
def bell() -> None:
    a = qlib.qubit()
    b = qlib.qubit()
    qlib.h(a)
    qlib.cx(a, b)
    output("a", qlib.measure(a).read())
    output("b", qlib.measure(b).read())


def circuit_stats(pkg, n_qubits: int) -> dict[str, int]:
    """Run one noiseless shot and return statistics of the executed physical circuit."""
    logger = CircuitExtractor()
    (
        EmulatorBuilder()
        .build(pkg, n_qubits=n_qubits)
        .with_simulator(Stim(random_seed=7))
        .with_event_hook(logger)
        .run()
    )
    circ = logger.shots[0].get_user_circuit()  # a pytket Circuit
    n_meas = sum(1 for cmd in circ.get_commands() if "Measure" in str(cmd))
    return {"depth": circ.depth(), "depth_2q": circ.depth_2q(), "measurements": n_meas}


def main() -> None:
    unencoded = bell.compile()
    encoded = SteaneBuilder.new(n_blocks=2).build().encode(bell.compile())

    print("unencoded:", circuit_stats(unencoded, n_qubits=2))
    print("encoded:  ", circuit_stats(encoded, n_qubits=15))  # 2*7 + 1 flag

    noisy = (
        EmulatorBuilder()
        .build(encoded, n_qubits=15)
        .with_simulator(Stim(random_seed=42))
        .with_error_model(DepolarizingErrorModel(random_seed=42, p_1q=1e-4, p_2q=1e-3))
        .with_shots(500)
        .run()
    )
    counts = noisy.collated_counts()
    print("noisy counts:", counts)
    agree = sum(n for k, n in counts.items() if dict(k)["a"] == dict(k)["b"])
    print(f"fraction of correlated outcomes: {agree / 500:.3f}")
    assert agree / 500 > 0.95


if __name__ == "__main__":
    main()
