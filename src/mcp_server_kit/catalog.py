from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogItem:
    id: str
    name: str
    category: str
    description: str


ITEMS = (
    CatalogItem("calc-001", "Pocket calculator", "utilities", "Deterministic arithmetic"),
    CatalogItem("docs-001", "Protocol handbook", "reference", "Local MCP reference"),
    CatalogItem("ops-001", "Health probe", "operations", "Service readiness example"),
)


def search_catalog(query: str, limit: int) -> list[CatalogItem]:
    needle = query.casefold().strip()
    if not needle:
        return list(ITEMS[:limit])
    return [
        item
        for item in ITEMS
        if needle in f"{item.name} {item.category} {item.description}".casefold()
    ][:limit]
