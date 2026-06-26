#!/usr/bin/env python3
"""
Ponytail MCP server — serves the lazy-senior-dev ruleset over stdio as a
prompt (user-invoked) and a tool (for hosts that pull context via tools).

It does NOT replace the always-on adapters; it's the clean option for hosts
whose only injection point is the prompt menu.

Requires the `mcp` extra: `pip install ponytail[mcp]`
"""

import sys

from .config import get_default_mode, normalize_mode
from .instructions import MODES, build_instructions, resolve_mode

try:
    from mcp.server import Server, NotificationOptions
    from mcp.server.models import InitializationOptions
    from mcp.types import Prompt, PromptArgument, Tool, TextContent
    import mcp.server.stdio
except ImportError:
    print(
        "MCP server requires the 'mcp' package. "
        "Install it with: pip install 'ponytail[mcp]'",
        file=sys.stderr,
    )
    sys.exit(1)


def create_server():
    """Create and return the MCP server instance."""
    server = Server("ponytail")

    @server.list_prompts()
    async def list_prompts():
        return [
            Prompt(
                name="ponytail",
                description="Lazy senior dev instructions: YAGNI, stdlib first, the smallest correct change.",
                arguments=[
                    PromptArgument(
                        name="mode",
                        description=f"Ponytail intensity: {', '.join(MODES)}. Omit for the configured default.",
                        required=False,
                    )
                ],
            )
        ]

    @server.get_prompt()
    async def get_prompt(name: str, arguments: dict | None):
        if name != "ponytail":
            raise ValueError(f"Unknown prompt: {name}")
        mode = (arguments or {}).get("mode", None)
        instructions = build_instructions(mode)
        return {
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": instructions,
                    },
                }
            ]
        }

    @server.list_tools()
    async def list_tools():
        return [
            Tool(
                name="ponytail_instructions",
                description="Return the Ponytail ruleset for the given intensity (lite, full, or ultra).",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "mode": {
                            "type": "string",
                            "enum": MODES,
                            "description": "Ponytail intensity. Omit for the configured default.",
                        }
                    },
                },
            )
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        if name != "ponytail_instructions":
            raise ValueError(f"Unknown tool: {name}")

        mode = arguments.get("mode", None) if arguments else None
        resolved_mode = resolve_mode(mode)
        instructions = build_instructions(resolved_mode)

        return {
            "content": [
                TextContent(
                    type="text",
                    text=instructions,
                )
            ],
            "structuredContent": {
                "mode": resolved_mode,
                "instructions": instructions,
            },
        }

    return server


async def run_server():
    """Run the MCP server over stdio."""
    server = create_server()
    async with mcp.server.stdio.stdio_server() as (read, write):
        await server.run(
            read,
            write,
            InitializationOptions(
                server_name="ponytail",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


def main():
    """Entry point for running the MCP server."""
    import asyncio
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()