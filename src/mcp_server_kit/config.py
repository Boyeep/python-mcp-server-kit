from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="MCP_", extra="ignore")

    environment: str = "development"
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    log_level: str = "INFO"
    auth_mode: str = "demo"
    bearer_tokens: str = ""
    rate_limit_requests: int = Field(default=60, ge=1)
    rate_limit_window_seconds: int = Field(default=60, ge=1)
    max_request_bytes: int = Field(default=1_048_576, ge=1024)
    allowed_hosts: str = "127.0.0.1,localhost,testserver"

    @model_validator(mode="after")
    def validate_auth(self) -> "Settings":
        if self.environment == "production" and self.auth_mode == "demo":
            raise ValueError("MCP_AUTH_MODE=demo is forbidden in production")
        if self.auth_mode not in {"demo", "bearer", "disabled"}:
            raise ValueError("MCP_AUTH_MODE must be demo, bearer, or disabled")
        if self.auth_mode == "bearer" and not self.bearer_tokens.strip():
            raise ValueError("MCP_BEARER_TOKENS is required when MCP_AUTH_MODE=bearer")
        return self

    @property
    def host_allowlist(self) -> set[str]:
        return {host.strip().lower() for host in self.allowed_hosts.split(",") if host.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
