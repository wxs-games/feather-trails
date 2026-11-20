"""Run a local Unity Editor C# method body through the connected Unity MCP."""
import asyncio
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    code = Path(sys.argv[1]).read_text(encoding="utf-8")
    params = StdioServerParameters(
        command="C:/uv-mcp/uvx.exe",
        args=["--from", "mcpforunityserver==10.3.0", "mcp-for-unity", "--transport", "stdio"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            await session.call_tool("set_active_instance", {"instance": "Weixin@6e422031"})
            if "--refresh" in sys.argv:
                refreshed = await session.call_tool("refresh_unity", {"mode": "force", "scope": "assets", "wait_for_ready": True})
                print("REFRESH", str(refreshed.content)[:800])
            arguments = {"action": "execute", "code": code}
            if "--allow-trash" in sys.argv:
                arguments["safety_checks"] = False
            result = await session.call_tool("execute_code", arguments)
            for block in result.content:
                if block.type == "text":
                    print(block.text)
            if result.isError:
                raise RuntimeError("Unity MCP execute_code failed")


if __name__ == "__main__":
    asyncio.run(main())
