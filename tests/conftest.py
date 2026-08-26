import pytest

from mcp_server_kit.security import Principal, current_principal


@pytest.fixture
def operator_scope():  # type: ignore[no-untyped-def]
    token = current_principal.set(
        Principal("test-operator", frozenset({"catalog:read", "calculator:use"}))
    )
    try:
        yield
    finally:
        current_principal.reset(token)
