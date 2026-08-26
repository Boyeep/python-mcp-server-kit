from mcp import Client

from mcp_server_kit.server import mcp


async def test_mcp_catalog_and_structured_tool_call(operator_scope: None) -> None:
    async with Client(mcp) as client:
        tools = await client.list_tools()
        assert [tool.name for tool in tools.tools] == ["calculate", "find_catalog"]

        result = await client.call_tool("calculate", {"operation": "add", "left": 2, "right": 3})
        assert result.is_error is False
        assert result.structured_content == {"operation": "add", "value": 5.0}

        resources = await client.list_resources()
        assert str(resources.resources[0].uri) == "catalog://items"

        prompts = await client.list_prompts()
        assert [prompt.name for prompt in prompts.prompts] == ["summarize_catalog"]
