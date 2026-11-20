"""Capture the active temporary desert art preview from Unity Scene View."""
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
            await session.call_tool("set_active_instance", {"instance": "Weixin@6e422031"})
            result = await session.call_tool("manage_camera", {
                "action": "screenshot",
                "capture_source": "scene_view",
                "output_folder": "Assets/Art/Environment/Desert/Generated_v01",
                "screenshot_file_name": "DesertLevel_v02_UnityPreview.png",
                "include_image": False,
            })
            for block in result.content:
                if block.type == "text":
                    print(block.text[:2500])


if __name__ == "__main__":
    asyncio.run(main())
