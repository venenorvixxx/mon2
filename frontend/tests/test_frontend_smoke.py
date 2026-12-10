import os
import urllib.request

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


def test_frontend_deployment_reachable():
    """Smoke-тест: фронтенд запущен и отдаёт стартовую страницу."""
    with urllib.request.urlopen(FRONTEND_URL, timeout=5) as response:
        assert response.status == 200
        body = response.read().decode("utf-8", errors="ignore").lower()
        assert len(body.strip()) > 0
        assert "<html" in body or "<div" in body