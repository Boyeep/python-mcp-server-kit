from typing import Literal

from mcp.server import MCPServer
from pydantic import BaseModel, Field

from mcp_server_kit.catalog import ITEMS, search_catalog
from mcp_server_kit.security import require_scope


class CalculationResult(BaseModel):
    operation: Literal["add", "subtract", "multiply", "divide"]
    value: float


class CatalogResult(BaseModel):
    id: str
    name: str
    category: str
    description: str


mcp = MCPServer(
    "Python MCP Server Kit",
    instructions="Generic, deterministic tools for validating a secure MCP deployment.",
)


@mcp.tool()
def calculate(
    operation: Literal["add", "subtract", "multiply", "divide"],
    left: float,
    right: float,
) -> CalculationResult:
    """Perform deterministic arithmetic with validated structured output."""
    require_scope("calculator:use")
    if operation == "divide" and right == 0:
        raise ValueError("Cannot divide by zero; provide a non-zero right operand")
    operations = {
        "add": left + right,
        "subtract": left - right,
        "multiply": left * right,
        "divide": left / right,
    }
    return CalculationResult(operation=operation, value=operations[operation])


@mcp.tool()
def find_catalog(
    query: str = "", limit: int = Field(default=5, ge=1, le=20)
) -> list[CatalogResult]:
    """Search the deterministic local catalog without external network access."""
    require_scope("catalog:read")
    return [CatalogResult.model_validate(item.__dict__) for item in search_catalog(query, limit)]


@mcp.resource("catalog://items")
def catalog_resource() -> list[CatalogResult]:
    """Return the full deterministic demo catalog."""
    require_scope("catalog:read")
    return [CatalogResult.model_validate(item.__dict__) for item in ITEMS]


@mcp.prompt()
def summarize_catalog(audience: Literal["developer", "operator"] = "developer") -> str:
    """Create a grounded instruction for summarizing the catalog resource."""
    require_scope("catalog:read")
    return (
        "Read catalog://items and summarize available capabilities for a "
        f"{audience}. Do not invent entries that are absent from the resource."
    )
