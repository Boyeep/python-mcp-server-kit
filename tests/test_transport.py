from starlette.testclient import TestClient

from mcp_server_kit.app import create_app
from mcp_server_kit.config import Settings


def test_health_endpoints_are_public() -> None:
    client = TestClient(create_app(Settings()))
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/ready").json() == {"status": "ready"}


def test_mcp_requires_bearer_token() -> None:
    client = TestClient(create_app(Settings()))
    response = client.post("/mcp", json={})
    assert response.status_code == 401
    assert response.json()["error"] == "invalid_token"
    assert response.headers["x-request-id"]


def test_request_size_limit() -> None:
    client = TestClient(create_app(Settings(max_request_bytes=1024)))
    response = client.post(
        "/mcp",
        content=b"x" * 1025,
        headers={"Authorization": "Bearer demo-reader"},
    )
    assert response.status_code == 413


def test_mcp_post_requires_content_length() -> None:
    def no_body():
        yield b""

    client = TestClient(create_app(Settings()))
    response = client.post(
        "/mcp",
        content=no_body(),
        headers={"Authorization": "Bearer demo-reader"},
    )
    assert response.status_code == 411


def test_rate_limit() -> None:
    client = TestClient(create_app(Settings(rate_limit_requests=1)))
    first = client.get("/health")
    second = client.get("/health")
    assert first.status_code == 200
    assert second.status_code == 429
