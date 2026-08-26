import pytest

from mcp_server_kit.server import calculate, find_catalog


def test_calculator_returns_structured_output(operator_scope: None) -> None:
    result = calculate("multiply", 6, 7)
    assert result.model_dump() == {"operation": "multiply", "value": 42.0}


def test_division_by_zero_is_readable(operator_scope: None) -> None:
    with pytest.raises(ValueError, match="non-zero"):
        calculate("divide", 1, 0)


def test_catalog_tool_returns_typed_items(operator_scope: None) -> None:
    result = find_catalog("health", 5)
    assert [item.id for item in result] == ["ops-001"]
