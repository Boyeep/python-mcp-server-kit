from mcp_server_kit.catalog import search_catalog


def test_catalog_search_is_deterministic() -> None:
    matches = search_catalog("protocol", 5)
    assert [item.id for item in matches] == ["docs-001"]


def test_catalog_limit_applies() -> None:
    assert len(search_catalog("", 2)) == 2
