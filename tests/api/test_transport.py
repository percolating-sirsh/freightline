"""HTTP boundary risks exercised independently of PostgreSQL persistence."""
from fastapi.testclient import TestClient
from fakes.repository import FakeRepository
from tests.util import real


def client() -> TestClient:
    utilities = real("utilities")()
    repository = FakeRepository()
    app = real("api")(
        real("shipments")(repository), real("incidents")(repository),
        real("approvals")(repository), real("identity")("test-secret-long-enough-not-for-production", utilities),
        real("telemetry")(), real("console")())
    return TestClient(app)


def test_authentication_origin_and_cookie() -> None:
    """API-2: Verified cookies and origin isolation protect browser mutations."""
    with client() as browser:
        assert browser.get("/api/shipments").status_code == 401
        denied = browser.post("/api/session", json={"username": "operator", "password": "freightline"},
                              headers={"Origin": "https://attacker.invalid"})
        assert denied.status_code == 403 and denied.json()["request_id"]
        login = browser.post("/api/session", json={"username": "operator", "password": "freightline"})
        assert login.status_code == 200
        cookie = login.headers["set-cookie"].lower()
        assert "httponly" in cookie and "samesite=strict" in cookie
        assert browser.get("/api/shipments").json()["shipments"]
        assert browser.delete("/api/session").status_code == 200
        assert browser.get("/api/session").status_code == 401


def test_validation_roles_and_request_ids() -> None:
    """API-1: Domain errors and invalid payloads retain a traceable typed boundary."""
    with client() as browser:
        browser.post("/api/session", json={"username": "viewer", "password": "freightline"})
        invalid = browser.post("/api/incidents", json={"unknown": True}, headers={"X-Request-ID": "trace-42"})
        assert invalid.status_code == 422
        assert invalid.json()["code"] == "VALIDATION_ERROR"
        assert invalid.json()["request_id"] == invalid.headers["x-request-id"] == "trace-42"
        denied = browser.post("/api/incidents", json={"shipment_id": "s1", "title": "Delay", "severity": "high",
                                                      "description": "Rail closure"})
        assert denied.status_code == 403 and denied.json()["code"] == "FORBIDDEN"
        assert browser.get("/").status_code == 200
        assert browser.get("/static/app.js").headers["content-type"].startswith("text/javascript")
        assert browser.get("/api/missing").json()["code"] == "NOT_FOUND"
