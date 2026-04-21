"""
Composio client — Claude Agent SDK integration.

Starts an MCP server backed by Composio Tool Router and runs a single
Claude query with access to 1000+ app actions.

Usage:
    python composio_client.py "Send email to alice@example.com about the launch"
    python composio_client.py --list-apps
"""

import asyncio
import os
import sys
import argparse

try:
    import anthropic
    from composio import Composio
except ImportError:
    print("Missing dependencies. Run: pip install composio anthropic")
    sys.exit(1)


def get_api_key() -> str:
    key = os.environ.get("COMPOSIO_API_KEY")
    if not key:
        raise EnvironmentError(
            "COMPOSIO_API_KEY not set.\n"
            "Get a free key at https://platform.composio.dev\n"
            "Then run: export COMPOSIO_API_KEY='your-key'"
        )
    return key


def list_apps(composio: "Composio") -> None:
    apps = composio.apps.list()
    print(f"\n{len(apps)} apps available:\n")
    for app in sorted(apps, key=lambda a: a.name):
        print(f"  {app.name:<30} {getattr(app, 'description', '')[:60]}")


async def run_query(prompt: str, user_id: str = "default") -> str:
    """Run a Claude query with Composio tools available via MCP."""
    api_key = get_api_key()
    composio = Composio(api_key=api_key)
    session = composio.create(user_id=user_id)

    client = anthropic.Anthropic()

    # Fetch available tools from the MCP session
    tools_response = session.get_tools()
    tools = tools_response if isinstance(tools_response, list) else []

    messages = [{"role": "user", "content": prompt}]
    system = (
        "You are a helpful assistant that can take real actions in external apps. "
        "When the user asks you to do something in an external service, use the "
        "available tools to actually do it. Always confirm what you did."
    )

    # Agentic loop
    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=system,
            tools=tools,
            messages=messages,
        )

        # Collect text output
        text_parts = [b.text for b in response.content if hasattr(b, "text")]

        if response.stop_reason == "end_turn":
            return "\n".join(text_parts)

        if response.stop_reason != "tool_use":
            return "\n".join(text_parts)

        # Execute tool calls via Composio
        messages.append({"role": "assistant", "content": response.content})
        tool_results = []

        for block in response.content:
            if block.type != "tool_use":
                continue

            print(f"  → {block.name}({_fmt_input(block.input)})")
            result = session.execute(
                action=block.name,
                params=block.input,
            )
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": str(result),
            })

        messages.append({"role": "user", "content": tool_results})


def _fmt_input(inp: dict) -> str:
    parts = [f"{k}={repr(v)[:40]}" for k, v in (inp or {}).items()]
    return ", ".join(parts[:3]) + ("..." if len(parts) > 3 else "")


def main() -> None:
    parser = argparse.ArgumentParser(description="Composio + Claude action runner")
    parser.add_argument("prompt", nargs="?", help="Action to perform")
    parser.add_argument("--list-apps", action="store_true", help="List available apps")
    parser.add_argument("--user-id", default="default", help="Composio user ID")
    args = parser.parse_args()

    api_key = get_api_key()
    composio = Composio(api_key=api_key)

    if args.list_apps:
        list_apps(composio)
        return

    if not args.prompt:
        parser.print_help()
        return

    print(f"\nRunning: {args.prompt}\n")
    result = asyncio.run(run_query(args.prompt, user_id=args.user_id))
    print(f"\nResult:\n{result}")


if __name__ == "__main__":
    main()
