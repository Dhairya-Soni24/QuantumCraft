"""Tests for POST /api/v1/challenges/{id}/evaluate.

No user_id is sent, so the grader never tries to record a submission in the database.
"""
import httpx
import pytest

from backend.main import app


async def evaluate(challenge_id, qubit_count, ast):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test/api/v1") as client:
        res = await client.post(
            f"/challenges/{challenge_id}/evaluate",
            json={"qubit_count": qubit_count, "circuit_ast": ast, "shots": 512},
        )
    return res


H0 = {"gate": "h", "targets": [0]}
X0 = {"gate": "x", "targets": [0]}
CX01 = {"gate": "cx", "targets": [0, 1]}


@pytest.mark.asyncio
@pytest.mark.parametrize("challenge_id", ["chal-001", "bell-state"])
async def test_bell_state_passes(challenge_id):
    res = await evaluate(challenge_id, 2, [H0, CX01])
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "passed"
    assert body["score"] == 50


@pytest.mark.asyncio
async def test_bell_state_fails_without_entanglement():
    body = (await evaluate("chal-001", 2, [H0])).json()
    assert body["status"] == "failed"
    assert body["score"] == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("qubits", [1, 2, 3])
async def test_bit_flip_passes_on_any_qubit_count(qubits):
    # Regression: the canvas defaults to 2 qubits, giving the key "01", not "1".
    body = (await evaluate("chal-002", qubits, [X0])).json()
    assert body["status"] == "passed", body
    assert body["score"] == 20


@pytest.mark.asyncio
async def test_bit_flip_passes_with_measurement():
    body = (await evaluate("bit-flip", 2, [X0, {"gate": "measure", "targets": [0]}])).json()
    assert body["status"] == "passed"


@pytest.mark.asyncio
@pytest.mark.parametrize("ast", [[], [H0], [{"gate": "x", "targets": [1]}]])
async def test_bit_flip_fails_when_qubit0_is_not_one(ast):
    body = (await evaluate("chal-002", 2, ast)).json()
    assert body["status"] == "failed"


@pytest.mark.asyncio
async def test_invalid_circuit_returns_400():
    res = await evaluate("chal-001", 2, [{"gate": "cx", "targets": [0]}])
    assert res.status_code == 400
