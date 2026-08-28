from app.config import settings

API = settings.api_prefix


def test_health_reports_zero_unlocked_vaults(client):
    """The endpoint exists, and the dangerous counter starts at zero."""
    res = client.get(f"{API}/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["vaults_unlocked"] == 0


def test_unknown_route_returns_a_problem_document(client):
    res = client.get(f"{API}/nope")
    assert res.status_code == 404
    assert res.headers["content-type"].startswith("application/problem+json")
    assert res.json()["code"] == "http_404"
