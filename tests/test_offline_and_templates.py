"""Offline fallbacks, built-in/seeded challenge mapping, and algorithm templates.

The database is always faked here, so these tests never touch Supabase.
"""
import math
import uuid

import httpx
import numpy as np
import pytest

from backend.curriculum_data import STARTER_COURSES, STARTER_LESSONS
from backend.main import app
from backend.routers import challenges_router, courses_router, users_router
from backend.routers.algorithms_router import TEMPLATES_CATALOG, _generate_qiskit_code
from backend.simulator import GateInstruction, SimulationRequest, run_qiskit_simulation


def _db_down():
    raise RuntimeError("database unreachable")


async def _get(path):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        return await c.get(path)


async def _post(path, body):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        return await c.post(path, json=body)


# --- Courses: every endpoint works offline -------------------------------------------------

@pytest.mark.asyncio
async def test_offline_course_list_details_and_lessons(monkeypatch):
    monkeypatch.setattr(courses_router, "get_supabase", _db_down)

    courses = (await _get("/courses/")).json()
    assert [c["id"] for c in courses] == [c["id"] for c in STARTER_COURSES]

    details = await _get("/courses/c-001")
    assert details.status_code == 200
    lessons = details.json()["lessons"]
    assert len(lessons) == 4
    assert [l["position"] for l in lessons] == [1, 2, 3, 4]
    assert "$$" in lessons[0]["content"]

    only_lessons = (await _get("/courses/c-002/lessons")).json()
    assert [l["course_id"] for l in only_lessons] == ["c-002"] * 4


@pytest.mark.asyncio
async def test_offline_unknown_course_is_404(monkeypatch):
    monkeypatch.setattr(courses_router, "get_supabase", _db_down)
    assert (await _get("/courses/nope")).status_code == 404
    assert (await _get("/courses/nope/lessons")).status_code == 404


@pytest.mark.asyncio
async def test_offline_course_difficulty_filter(monkeypatch):
    monkeypatch.setattr(courses_router, "get_supabase", _db_down)
    courses = (await _get("/courses/?difficulty=Advanced")).json()
    assert [c["difficulty"] for c in courses] == ["advanced"]


def test_every_starter_lesson_belongs_to_a_starter_course():
    course_ids = {c["id"] for c in STARTER_COURSES}
    assert len(STARTER_LESSONS) == 11
    assert {l["course_id"] for l in STARTER_LESSONS} == course_ids
    assert len({l["id"] for l in STARTER_LESSONS}) == len(STARTER_LESSONS)


# --- Users: offline profile is a generic student -------------------------------------------

def test_offline_profile_is_not_a_real_person_or_admin(monkeypatch):
    monkeypatch.setattr(users_router, "get_supabase", _db_down)
    user_id = str(uuid.uuid4())
    user = users_router.get_user_profile(user_id)["user"]
    assert user == {"id": user_id, "email": "", "full_name": "Offline User", "role": "student"}


# --- Challenges: seeded UUIDs <-> built-in ids ---------------------------------------------

SEEDED_BIT_FLIP = str(uuid.uuid4())


class FakeTable:
    def __init__(self, db, name):
        self.db, self.name, self.filters = db, name, {}

    def select(self, *_):
        return self

    def eq(self, column, value):
        self.filters[column] = value
        return self

    def insert(self, row):
        self.db.inserted.append((self.name, row))
        return self

    def execute(self):
        rows = [r for r in self.db.rows.get(self.name, [])
                if all(r.get(k) == v for k, v in self.filters.items())]
        return type("Res", (), {"data": rows})()


class FakeDB:
    def __init__(self):
        self.inserted = []
        self.rows = {"challenges": [{"id": SEEDED_BIT_FLIP, "title": "Quantum Bit Flip (|1⟩ State)"}]}

    def table(self, name):
        return FakeTable(self, name)


@pytest.fixture
def fake_db(monkeypatch):
    db = FakeDB()
    monkeypatch.setattr(challenges_router, "get_supabase", lambda: db)
    return db


def _bit_flip_body(gate, user_id=None):
    # One qubit so the result does not depend on the 2-qubit grading fix in another branch.
    return {"qubit_count": 1, "shots": 256, "user_id": user_id,
            "circuit_ast": [{"gate": gate, "targets": [0]}]}


@pytest.mark.asyncio
async def test_seeded_uuid_uses_the_real_grader(fake_db):
    # Before: a UUID id fell through to "any non-empty circuit passes", so H passed.
    res = (await _post(f"/challenges/{SEEDED_BIT_FLIP}/evaluate", _bit_flip_body("h"))).json()
    assert res["status"] == "failed"
    res = (await _post(f"/challenges/{SEEDED_BIT_FLIP}/evaluate", _bit_flip_body("x"))).json()
    assert res["status"] == "passed" and res["score"] == 20


@pytest.mark.asyncio
async def test_builtin_id_submission_is_recorded_under_seeded_uuid(fake_db):
    user_id = str(uuid.uuid4())
    await _post("/challenges/chal-002/evaluate", _bit_flip_body("x", user_id))
    assert len(fake_db.inserted) == 1
    table, row = fake_db.inserted[0]
    assert table == "challenge_submissions"
    assert row["challenge_id"] == SEEDED_BIT_FLIP
    assert row["user_id"] == user_id and row["status"] == "passed"


@pytest.mark.asyncio
async def test_unseeded_builtin_challenge_is_not_inserted(fake_db):
    # chal-001 has no seeded row in the fake DB: skip the insert instead of violating the FK.
    body = {"qubit_count": 2, "shots": 256, "user_id": str(uuid.uuid4()),
            "circuit_ast": [{"gate": "h", "targets": [0]}, {"gate": "cx", "targets": [0, 1]}]}
    res = (await _post("/challenges/chal-001/evaluate", body)).json()
    assert res["status"] == "passed"
    assert fake_db.inserted == []


# --- Algorithm templates ------------------------------------------------------------------

def test_qft_template_computes_the_fourier_transform():
    qft = next(t for t in TEMPLATES_CATALOG if t["id"] == "qft-3qubit")
    for j in range(8):
        prep = [GateInstruction(gate="x", targets=[q]) for q in range(3) if j >> q & 1]
        out = run_qiskit_simulation(SimulationRequest(
            qubit_count=3, circuit_ast=prep + [GateInstruction(**g) for g in qft["circuit_ast"]]))
        amps = np.array([complex(a, b) for a, b in out["state_vector"]])
        expected = np.exp(2j * np.pi * j * np.arange(8) / 8) / math.sqrt(8)
        assert np.allclose(amps, expected, atol=1e-6), f"QFT|{j}> is wrong"


def test_qiskit_code_generator_covers_all_gates():
    ast = [
        {"gate": "y", "targets": [0]},
        {"gate": "sdg", "targets": [0]},
        {"gate": "tdg", "targets": [1]},
        {"gate": "rx", "targets": [0], "params": [0.5]},
        {"gate": "ry", "targets": [1], "params": [0.25]},
        {"gate": "p", "targets": [0], "params": [1.0]},
        {"gate": "measure", "targets": [1], "classical_reg": 0},
    ]
    code = _generate_qiskit_code(ast, 2)
    assert "qc = QuantumCircuit(2, 2)" in code
    for line in ["qc.y(0)", "qc.sdg(0)", "qc.tdg(1)", "qc.rx(0.5, 0)", "qc.ry(0.25, 1)",
                 "qc.p(1.0, 0)", "qc.measure(1, 0)"]:
        assert line in code
    assert "qc.rz" not in code


def test_qiskit_code_generator_rejects_unknown_gates():
    with pytest.raises(ValueError):
        _generate_qiskit_code([{"gate": "warp", "targets": [0]}], 1)
