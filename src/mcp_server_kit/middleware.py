import json
import time
import uuid
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable
from typing import Any

import structlog

from mcp_server_kit.config import Settings
from mcp_server_kit.security import Principal, TokenStore, current_principal

ASGIApp = Callable[
    [dict[str, Any], Callable[..., Awaitable[dict[str, Any]]], Callable[..., Awaitable[None]]],
    Awaitable[None],
]
log = structlog.get_logger()


async def json_response(
    send: Callable[..., Awaitable[None]], status: int, payload: dict[str, str]
) -> None:
    body = json.dumps(payload).encode()
    headers = [
        (b"content-type", b"application/json"),
        (b"content-length", str(len(body)).encode()),
    ]
    if request_id := payload.get("request_id"):
        headers.append((b"x-request-id", request_id.encode()))
    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": headers,
        }
    )
    await send({"type": "http.response.body", "body": body})


class SecurityMiddleware:
    def __init__(self, app: ASGIApp, settings: Settings) -> None:
        self.app = app
        self.settings = settings
        self.tokens = TokenStore(settings)
        self.requests: dict[str, deque[float]] = defaultdict(deque)

    async def __call__(
        self,
        scope: dict[str, Any],
        receive: Callable[..., Awaitable[dict[str, Any]]],
        send: Callable[..., Awaitable[None]],
    ) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = {key.decode().lower(): value.decode() for key, value in scope.get("headers", [])}
        request_id = headers.get("x-request-id", str(uuid.uuid4()))[:128]
        path = scope.get("path", "")
        host = headers.get("host", "").split(":", 1)[0].lower()
        if host not in self.settings.host_allowlist:
            await json_response(send, 400, {"error": "invalid_host", "request_id": request_id})
            return
        raw_length = headers.get("content-length")
        if scope.get("method") == "POST" and path == "/mcp" and raw_length is None:
            await json_response(
                send, 411, {"error": "content_length_required", "request_id": request_id}
            )
            return
        try:
            length = int(raw_length or 0)
        except ValueError:
            await json_response(
                send, 400, {"error": "invalid_content_length", "request_id": request_id}
            )
            return
        if length > self.settings.max_request_bytes:
            await json_response(send, 413, {"error": "request_too_large", "request_id": request_id})
            return

        principal = Principal("health-probe", frozenset())
        if path not in {"/health", "/ready"} and self.settings.auth_mode != "disabled":
            scheme, _, credential = headers.get("authorization", "").partition(" ")
            principal = self.tokens.verify(credential) if scheme.lower() == "bearer" else None  # type: ignore[assignment]
            if principal is None:
                await json_response(send, 401, {"error": "invalid_token", "request_id": request_id})
                return
        elif self.settings.auth_mode == "disabled":
            principal = Principal("anonymous", frozenset({"*"}))

        key = principal.subject
        now = time.monotonic()
        bucket = self.requests[key]
        while bucket and bucket[0] <= now - self.settings.rate_limit_window_seconds:
            bucket.popleft()
        if len(bucket) >= self.settings.rate_limit_requests:
            await json_response(
                send, 429, {"error": "rate_limit_exceeded", "request_id": request_id}
            )
            return
        bucket.append(now)

        token = current_principal.set(principal)
        started = time.perf_counter()

        async def send_with_request_id(message: dict[str, Any]) -> None:
            if message["type"] == "http.response.start":
                message.setdefault("headers", []).append((b"x-request-id", request_id.encode()))
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            current_principal.reset(token)
            log.info(
                "request.complete",
                request_id=request_id,
                path=path,
                subject=principal.subject,
                duration_ms=round((time.perf_counter() - started) * 1000, 2),
            )
