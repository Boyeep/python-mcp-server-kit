import uvicorn

from mcp_server_kit.config import get_settings


def run() -> None:
    settings = get_settings()
    uvicorn.run(
        "mcp_server_kit.app:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        proxy_headers=False,
    )


if __name__ == "__main__":
    run()
