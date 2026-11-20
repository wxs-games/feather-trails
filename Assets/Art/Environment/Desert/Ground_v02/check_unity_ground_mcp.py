"""Read-only Unity MCP inspection of the current editor and ground assets."""
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(
        command="C:/uv-mcp/uvx.exe",
        args=["--from", "mcpforunityserver==10.3.0", "mcp-for-unity", "--transport", "stdio"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            for tool in tools.tools:
                if tool.name in ("read_console", "manage_editor", "manage_asset", "manage_scene", "execute_code", "set_active_instance"):
                    print("UNITY_TOOL", tool.name, tool.inputSchema)


if __name__ == "__main__":
    asyncio.run(main())
