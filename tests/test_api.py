"""API tests for 200, 401, 403 and 422 behaviour (stub model, no OpenAI calls)."""
import os

os.environ["USE_STUB"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402

client = TestClient(app)
PASSWORD = os.getenv("DEMO_PASSWORD", "afya-demo-2024")


def token(user):
    return client.post("/token", json={"username": user, "password": PASSWORD}).json()["access_token"]


def test_health_open():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["version"] == "1.0.0"


def test_bad_login_401():
    assert client.post("/token", json={"username": "nurse.wanjiru", "password": "wrongpass"}).status_code == 401


def test_triage_without_token_401():
    assert client.post("/triage", json={"message": "My child has a fever"}).status_code == 401


def test_triage_receptionist_403():
    r = client.post("/triage", json={"message": "My child has a fever"},
                    headers={"Authorization": f"Bearer {token('reception.amina')}"})
    assert r.status_code == 403


def test_triage_bad_input_422():
    r = client.post("/triage", json={"message": "hi", "patient_age": 300},
                    headers={"Authorization": f"Bearer {token('nurse.wanjiru')}"})
    assert r.status_code == 422


def test_triage_nurse_200():
    r = client.post("/triage", json={"message": "He has chest pain and cannot breathe"},
                    headers={"Authorization": f"Bearer {token('nurse.wanjiru')}"})
    assert r.status_code == 200 and r.json()["priority"] == "EMERGENCY" and r.json()["disclaimer"]


def test_admin_stats_403_for_nurse():
    r = client.get("/admin/stats", headers={"Authorization": f"Bearer {token('nurse.wanjiru')}"})
    assert r.status_code == 403
