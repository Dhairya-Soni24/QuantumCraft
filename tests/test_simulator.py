"""Unit tests for backend/simulator.py. Pure in-process: no database, no network."""
import math

import pytest

from backend.simulator import GateInstruction, SimulationRequest, run_qiskit_simulation


def g(gate, targets, params=None, classical_reg=None):
    return GateInstruction(gate=gate, targets=targets, params=params, classical_reg=classical_reg)


def simulate(qubits, ast, shots=1024):
    return run_qiskit_simulation(SimulationRequest(qubit_count=qubits, circuit_ast=ast, shots=shots))


def amplitudes(result):
    return [complex(re, im) for re, im in result["state_vector"]]


def test_empty_circuit_stays_in_ground_state():
    out = simulate(2, [])
    assert out["status"] == "success"
    assert out["counts"] == {"00": 1024}
    amps = amplitudes(out)
    assert abs(amps[0] - 1) < 1e-9
    assert all(abs(a) < 1e-9 for a in amps[1:])


def test_x_on_qubit0_sets_rightmost_bit():
    # Qiskit is little-endian: qubit 0 is the rightmost character of the key.
    out = simulate(2, [g("x", [0])])
    assert out["counts"] == {"01": 1024}


def test_bell_state_counts_and_amplitudes():
    out = simulate(2, [g("h", [0]), g("cx", [0, 1])])
    assert set(out["counts"]) <= {"00", "11"}
    assert sum(out["counts"].values()) == 1024
    amps = amplitudes(out)
    r = 1 / math.sqrt(2)
    assert abs(amps[0] - r) < 1e-6 and abs(amps[3] - r) < 1e-6


def test_bell_state_qubits_are_fully_mixed():
    out = simulate(2, [g("h", [0]), g("cx", [0, 1])])
    for vec in out["bloch_vectors"]:
        assert abs(vec["x"]) < 1e-6 and abs(vec["y"]) < 1e-6 and abs(vec["z"]) < 1e-6


def test_bloch_vectors_for_basis_and_plus_states():
    out = simulate(2, [g("h", [0]), g("x", [1])])
    q0, q1 = out["bloch_vectors"]
    assert (q0["x"], q0["z"]) == pytest.approx((1.0, 0.0), abs=1e-6)
    assert (q1["x"], q1["z"]) == pytest.approx((0.0, -1.0), abs=1e-6)


def test_toffoli_flips_target_only_when_both_controls_set():
    out = simulate(3, [g("x", [0]), g("x", [1]), g("ccx", [0, 1, 2])])
    assert out["counts"] == {"111": 1024}
    out = simulate(3, [g("x", [0]), g("toffoli", [0, 1, 2])])
    assert out["counts"] == {"001": 1024}


def test_rx_pi_acts_like_x():
    out = simulate(1, [g("rx", [0], params=[math.pi])])
    assert out["counts"] == {"1": 1024}


def test_measurement_uses_qasm_backend_and_classical_register():
    out = simulate(2, [g("x", [0]), g("measure", [0], classical_reg=1), g("measure", [1], classical_reg=0)])
    assert out["backend_used"] == "qiskit_qasm_simulator"
    # q0 (=1) lands in c1, so the key's left character is 1.
    assert out["counts"] == {"10": 1024}


def test_partial_measurement_only_reads_measured_qubits():
    # Regression: an empty QuantumCircuit is falsy, so measurements used to be
    # skipped and counts came from the full statevector instead.
    out = simulate(2, [g("x", [0]), g("measure", [1])])
    assert out["counts"] == {"00": 1024}


@pytest.mark.parametrize(
    "ast, message",
    [
        ([g("h", [2])], "out of bounds"),
        ([g("cx", [0])], "requires exactly 2"),
        ([g("ccx", [0, 1])], "requires exactly 3"),
        ([g("warp", [0])], "Unsupported"),
        ([g("measure", [])], "at least one target"),
    ],
)
def test_invalid_circuits_raise_value_error(ast, message):
    with pytest.raises(ValueError, match=message):
        simulate(2, ast)


def test_zero_qubits_rejected():
    with pytest.raises(ValueError, match="positive"):
        simulate(0, [])
