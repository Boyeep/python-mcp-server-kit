import pytest

from mcp_server_kit.config import Settings
from mcp_server_kit.security import PermissionDeniedError, TokenStore, require_scope


def test_demo_token_scopes() -> None:
    store = TokenStore(Settings())
    principal = store.verify("demo-operator")
    assert principal is not None
    assert principal.scopes == {"catalog:read", "calculator:use"}


def test_invalid_token_is_rejected() -> None:
    assert TokenStore(Settings()).verify("wrong") is None


def test_scope_is_required() -> None:
    with pytest.raises(PermissionDeniedError, match="catalog:read"):
        require_scope("catalog:read")


def test_demo_auth_forbidden_in_production() -> None:
    with pytest.raises(ValueError, match="forbidden"):
        Settings(environment="production", auth_mode="demo")
