import os
import tempfile

import pytest
from fastapi.testclient import TestClient

from app import db


@pytest.fixture()
def client(monkeypatch):
    path = os.path.join(tempfile.mkdtemp(), "test.db")
    monkeypatch.setattr(db, "DB_PATH", path)
    from app.main import app
    with TestClient(app) as c:
        yield c


def post(c, **kw):
    body = {"patient_id": "p1", "description": "headache", "severity": 5, **kw}
    return c.post("/api/symptoms", json=body)


def test_valid_entry(client):
    r = post(client)
    assert r.status_code == 201 and "success" in r.json()["message"].lower()


@pytest.mark.parametrize("bad", [{"description": ""}, {"description": "   "}, {"severity": 0}, {"severity": 11}, {"severity": "x"}, {"patient_id": "a b!"}])
def test_invalid_entries(client, bad):
    assert post(client, **bad).status_code == 422


def test_sorted_and_isolated_per_patient(client):
    for i in range(5):
        post(client, description=f"s{i}", severity=i + 1)
    post(client, patient_id="other")
    logs = client.get("/api/patients/p1/symptoms").json()
    assert len(logs) == 5
    stamps = [l["timestamp"] for l in logs]
    assert stamps == sorted(stamps) and len(set(stamps)) == 5
    assert [l["description"] for l in logs] == [f"s{i}" for i in range(5)]


def test_sql_injection_is_inert(client):
    post(client, description="x'); DROP TABLE symptom_logs;--")
    assert len(client.get("/api/patients/p1/symptoms").json()) == 1


def test_trend_average(client):
    post(client, severity=2); post(client, severity=6)
    t = client.get("/api/patients/p1/trend").json()
    assert len(t) == 1 and t[0]["avg_severity"] == 4.0 and t[0]["count"] == 2


def test_empty_patient(client):
    assert client.get("/api/patients/nobody/symptoms").json() == []
    assert client.get("/api/patients/nobody/trend").json() == []
