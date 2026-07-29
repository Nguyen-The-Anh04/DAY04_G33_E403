from __future__ import annotations

from typing import Any


def summarize(items: list[dict[str, Any]] | None = None, max_items: int = 5, style: str = "brief") -> dict[str, Any]:
    items = items or []
    selected = items[:max_items]

    if style == "brief":
        lines = [f"- {item.get('title', '')}" for item in selected if item.get("title")]
        markdown = "\n".join(lines) if lines else "No items to summarize."
    elif style == "bullet":
        lines = [f"- {item.get('title', '')}: {item.get('summary', '')[:200]}" for item in selected if item.get("title")]
        markdown = "\n".join(lines) if lines else "No items to summarize."
    elif style == "numbered":
        lines = [f"{index + 1}. {item.get('title', '')}" for index, item in enumerate(selected) if item.get("title")]
        markdown = "\n".join(lines) if lines else "No items to summarize."
    else:
        lines = [f"- {item.get('title', '')}" for item in selected if item.get("title")]
        markdown = "\n".join(lines) if lines else "No items to summarize."

    return {
        "tool": "summarize",
        "style": style,
        "max_items": max_items,
        "summary": markdown,
        "item_count": len(selected),
    }