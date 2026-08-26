from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp_server_kit.config import Settings, get_settings
from mcp_server_kit.middleware import SecurityMiddleware
from mcp_server_kit.server import mcp


@mcp.custom_route("/health", methods=["GET"])  # type: ignore[untyped-decorator]
async def health(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


@mcp.custom_route("/ready", methods=["GET"])  # type: ignore[untyped-decorator]
async def ready(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ready"})


def create_app(settings: Settings | None = None) -> SecurityMiddleware:
    return SecurityMiddleware(mcp.streamable_http_app(), settings or get_settings())


app = create_app()
