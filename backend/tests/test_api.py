from fastapi.testclient import TestClient
from tests.conftest import auth_headers


def test_deployment_health_and_root(client: TestClient):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    root = client.get("/")
    assert root.status_code == 200
    data = root.json()
    assert data["name"] == "AppMonitor"
    assert "/monitors" in data["endpoints"].values()


def test_protected_routes_require_auth(client: TestClient):
    for path in ("/auth/me", "/monitors/", "/monitors/stats", "/checks/", "/alerts/"):
        resp = client.get(path)
        assert resp.status_code in (401, 403), f"Expected 401/403 for {path}, got {resp.status_code}"


def test_login_and_me(client: TestClient):
    headers = auth_headers(client, "admin", "admin")
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["username"] == "admin"

    bad = client.post("/auth/login", data={"username": "admin", "password": "wrong"})
    assert bad.status_code == 401


def test_monitor_crud_and_access_isolation(client: TestClient):
    h_admin = auth_headers(client, "admin", "admin")
    h_admin2 = auth_headers(client, "admin2", "admin2")
    h_super = auth_headers(client, "superadmin", "superadmin")

    payload = {
        "name": "Example Site",
        "description": "Autotest monitor",
        "url": "https://example.com",
        "method": "GET",
        "expected_status": 200,
        "check_interval_seconds": 60,
        "is_enabled": True,
    }
    created = client.post("/monitors/", json=payload, headers=h_admin)
    assert created.status_code == 201
    monitor = created.json()
    mon_id = monitor["id"]
    assert monitor["name"] == "Example Site"

    # admin видит свой монитор
    assert any(m["id"] == mon_id for m in client.get("/monitors/", headers=h_admin).json())

    # admin2 не должен видеть чужой монитор и должен получить 404 по ID
    assert all(m["id"] != mon_id for m in client.get("/monitors/", headers=h_admin2).json())
    assert client.get(f"/monitors/{mon_id}", headers=h_admin2).status_code == 404

    # superadmin видит монитор
    assert any(m["id"] == mon_id for m in client.get("/monitors/", headers=h_super).json())

    # Обновление
    updated = client.put(
        f"/monitors/{mon_id}",
        json={"name": "Updated Site", "is_enabled": False},
        headers=h_admin,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated Site"
    assert updated.json()["is_enabled"] is False

    # Статистика
    stats = client.get("/monitors/stats", headers=h_admin)
    assert stats.status_code == 200
    assert stats.json()["total_monitors"] >= 1

    # Удаление
    deleted = client.delete(f"/monitors/{mon_id}", headers=h_admin)
    assert deleted.status_code == 204
    assert client.get(f"/monitors/{mon_id}", headers=h_admin).status_code == 404


def test_checks_and_alerts_endpoints(client: TestClient):
    headers = auth_headers(client, "admin", "admin")

    checks_resp = client.get("/checks/", headers=headers)
    assert checks_resp.status_code == 200
    assert isinstance(checks_resp.json(), list)

    missing_check = client.get("/checks/999999", headers=headers)
    assert missing_check.status_code == 404

    alerts_resp = client.get("/alerts/", headers=headers)
    assert alerts_resp.status_code == 200
    assert isinstance(alerts_resp.json(), list)