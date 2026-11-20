"""Inspect Unity import status for the second-level Blender assets."""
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
            result = await session.call_tool("set_active_instance", {"instance": "Weixin@6e422031"})
            print("INSTANCE", result.content)
            code_tool = next(t for t in (await session.list_tools()).tools if t.name == "execute_code")
            print("EXECUTE_CODE_DESC", code_tool.description[:4000])
            refresh_tool = next(t for t in (await session.list_tools()).tools if t.name == "refresh_unity")
            print("REFRESH_SCHEMA", refresh_tool.inputSchema)
            for name in ("manage_camera", "manage_graphics", "manage_scene"):
                tool = next(t for t in (await session.list_tools()).tools if t.name == name)
                print("TOOL_SCHEMA", name, tool.inputSchema)
                if name == "manage_camera":
                    print("CAMERA_DESC", " | ".join(line for line in tool.description.splitlines() if "screenshot" in line.lower() or "capture" in line.lower()))
            paths = [
                "Assets/Art/Environment/Desert/Generated_v01/DesertGate_v06.fbx",
                "Assets/Art/Environment/Desert/Generated_v01/PalmTree_v02.fbx",
                "Assets/Art/Environment/Desert/Generated_v01/RockSmall_v02.fbx",
                "Assets/Art/Environment/Desert/Generated_v01/RockMedium_v02.fbx",
                "Assets/Art/Environment/Desert/Generated_v01/RockLarge_v02.fbx",
                "Assets/Art/Environment/Desert/Generated_v01/Signpost_v02.fbx",
                "Assets/Art/Environment/Desert/Generated_v01/Backpack_v02.fbx",
            ]
            for path in paths:
                r = await session.call_tool("manage_asset", {"action": "get_info", "path": path})
                print("ASSET", path.rsplit("/", 1)[-1], str(r.content)[:900])
            r = await session.call_tool("read_console", {"action": "get", "types": ["error"], "count": 20})
            print("CONSOLE_ERRORS", str(r.content)[:3000])
            r = await session.call_tool("read_console", {"action": "get", "types": ["warning"], "count": 30, "filter_text": "DesertGate_v07"})
            print("GATE_V07_WARNINGS", str(r.content)[:1800])


if __name__ == "__main__":
    asyncio.run(main())
