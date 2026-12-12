"""End-to-end acceptance against an isolated, durable PostgreSQL database."""
import os
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

from fastapi.testclient import TestClient
from freightline.app import create_app


def client() -> TestClient:
    url = os.environ.get("TEST_DATABASE_URL",
                         "postgresql://freightline:freightline_local_dev@127.0.0.1:5456/freightline_test")
    if not urlparse(url).path.endswith("_test"):
        raise ValueError("Acceptance requires a dedicated database ending _test")
    return TestClient(create_app(url, "freightline-acceptance-session-secret"))


def login(http: TestClient, name: str) -> None:
    response = http.post("/api/session", json={"username": name, "password": "freightline"})
    assert response.status_code == 200


def shipment(http: TestClient) -> str:
    return http.get("/api/shipments").json()["shipments"][0]["id"]


def test_tenants_sessions_and_health() -> None:
    """SHI-1: Real sessions enforce tenant boundaries through every read surface."""
    with client() as http:
        assert http.get("/api/health").json()["database"] is True
        assert http.get("/api/shipments").status_code == 401
        login(http, "operator")
        north = shipment(http)
        assert http.get(f"/api/shipments/{north}").status_code == 200
        login(http, "outsider")
        assert shipment(http) != north
        assert http.get(f"/api/shipments/{north}").status_code == 404
        denied = http.post("/api/incidents", json={"shipment_id": north, "title": "Foreign load",
                           "severity": "high", "description": "Cross tenant attempt"})
        assert denied.status_code == 404
        assert all(row["shipment_id"] != north for row in http.get("/api/incidents").json()["incidents"])
        assert all(row["shipment_id"] != north for row in http.get("/api/approvals").json()["approvals"])
        assert all(row["shipment_id"] != north for row in http.get("/api/audit").json()["events"])


def test_roles_maker_checker_and_exact_amount() -> None:
    """APP-1: Real writes require roles and an independent monetary decision."""
    with client() as http:
        login(http, "viewer")
        payload = {"shipment_id": shipment(http), "kind": "reroute", "amount_minor": 12345,
                   "reason": "Acceptance alternate corridor"}
        assert http.post("/api/approvals", json=payload).status_code == 403
        login(http, "manager")
        own = http.post("/api/approvals", json=payload).json()
        decide = {"version": 1, "decision": "approved"}
        assert http.post(f"/api/approvals/{own['id']}/decision", json=decide).status_code == 403
        login(http, "operator")
        request = http.post("/api/approvals", json=payload).json()
        assert http.post(f"/api/approvals/{request['id']}/decision", json=decide).status_code == 403
        login(http, "manager")
        result = http.post(f"/api/approvals/{request['id']}/decision", json=decide)
        assert result.status_code == 200 and result.json()["amount_minor"] == 12345
        assert result.json()["version"] == 2 and result.json()["state"] == "approved"
        assert http.post(f"/api/approvals/{request['id']}/decision", json=decide).status_code == 409


def test_concurrent_version_is_atomic_and_survives_restart() -> None:
    """REP-2: Concurrent same-version writes have one winner and persist across app lifecycles."""
    with client() as http:
        login(http, "operator")
        sid = shipment(http)
        created = http.post("/api/incidents", json={"shipment_id": sid, "title": "Concurrent dispatch",
                            "severity": "high", "description": "Version conflict acceptance"}).json()
        path = f"/api/incidents/{created['id']}"
        change = {"version": 1, "owner": "Dispatch QA", "state": "investigating"}
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: http.patch(path, json=change), range(2)))
        assert sorted(response.status_code for response in results) == [200, 409]
        audit = http.get("/api/audit").json()["events"]
        traces = [response.headers["x-request-id"] for response in results]
        assert sum(row["request_id"] in traces for row in audit) == 1
    with client() as restarted:
        login(restarted, "operator")
        detail = restarted.get(f"/api/shipments/{sid}").json()
        row = next(item for item in detail["incidents"] if item["id"] == created["id"])
        assert row["version"] == 2 and row["owner"] == "Dispatch QA"
