"""Print a Notion page as indented plain text with the async client.

This is a standalone async companion to the existing
``parse_text_from_any_block_type`` example. Unlike that synchronous,
top-level-only port, this version uses ``AsyncClient`` and
``async_iterate_paginated_api`` and recursively walks child blocks.

Set ``NOTION_API_KEY`` and ``NOTION_PAGE_ID`` in the environment (or in a
``.env`` file when ``python-dotenv`` is installed). When either value is
missing, the script asks for it interactively, matching the conventions of
the other examples in notion-sdk-py.
"""

import asyncio
import os
from typing import Any, AsyncIterator, Dict, Iterable

from notion_client import AsyncClient
from notion_client.helpers import async_iterate_paginated_api

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:  # python-dotenv is optional for the examples.
    pass
else:
    load_dotenv()


def get_setting(name: str, prompt: str) -> str:
    """Return an environment setting, asking interactively when it is unset."""
    value = os.getenv(name, "").strip()
    while not value:
        value = input(prompt).strip()
    return value


def rich_text_to_plain_text(rich_text: Iterable[Dict[str, Any]]) -> str:
    """Join the ``plain_text`` fields of a Notion rich-text array."""
    return "".join(item.get("plain_text", "") for item in rich_text)


def block_to_plain_text(block: Dict[str, Any]) -> str:
    """Extract a readable one-line representation from a single block."""
    block_type = block.get("type", "unknown")
    data = block.get(block_type) or {}

    if data.get("rich_text"):
        text = rich_text_to_plain_text(data["rich_text"])
    elif block_type in {"child_page", "child_database"}:
        text = data.get("title", "")
    elif block_type == "equation":
        text = data.get("expression", "")
    elif block_type == "table":
        text = f"Table width: {data.get('table_width', 'unknown')}"
    elif block_type == "table_of_contents":
        text = f"ToC color: {data.get('color', 'default')}"
    elif block_type == "synced_block":
        synced_from = data.get("synced_from")
        if synced_from:
            source_type = synced_from.get("type", "")
            text = f"Synced from block: {synced_from.get(source_type, '')}"
        else:
            text = "Original synced block"
    elif block_type == "unsupported":
        text = "[Unsupported block type]"
    elif block_type in {"breadcrumb", "column_list", "divider"}:
        text = "No text available"
    else:
        # Media and link-like blocks expose their target in one of these
        # shapes. Captions, when present, are more useful than a bare URL.
        url = data.get("url", "")
        if not url and isinstance(data.get("external"), dict):
            url = data["external"].get("url", "")
        if not url and isinstance(data.get("file"), dict):
            url = data["file"].get("url", "")

        caption = rich_text_to_plain_text(data.get("caption") or [])
        if caption and url:
            text = f"{caption}: {url}"
        else:
            text = caption or url or "[Needs case added]"

    return f"{block_type}: {text}"


async def iter_block_text(
    notion: AsyncClient, block_id: str, depth: int = 0
) -> AsyncIterator[str]:
    """Yield indented plain-text lines for a block and all its descendants."""
    async for block in async_iterate_paginated_api(
        notion.blocks.children.list, block_id=block_id
    ):
        yield f"{'  ' * depth}{block_to_plain_text(block)}"

        # Child databases are containers for rows rather than page blocks;
        # recursing into them with blocks.children.list is not meaningful.
        if block.get("has_children") and block.get("type") != "child_database":
            async for line in iter_block_text(notion, block["id"], depth + 1):
                yield line


async def main() -> None:
    notion_api_key = get_setting(
        "NOTION_API_KEY", "Enter your Notion integration token: "
    )
    notion_page_id = get_setting("NOTION_PAGE_ID", "Enter the Notion page ID: ")

    notion = AsyncClient(auth=notion_api_key)
    print("Retrieving blocks asynchronously...")
    async for line in iter_block_text(notion, notion_page_id):
        print(line)


if __name__ == "__main__":
    asyncio.run(main())
