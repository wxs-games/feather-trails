import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params=StdioServerParameters(command="C:/uv-mcp/uvx.exe",args=["--from","mcpforunityserver==10.3.0","mcp-for-unity","--transport","stdio"])
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            await session.call_tool("set_active_instance",{"instance":"Weixin@6e422031"})
            for label, args in [("ARC",{"action":"get","types":["log"],"filter_text":"CoconutArcTest","count":10}),("ERRORS",{"action":"get","types":["error"],"count":20})]:
                print(label,(await session.call_tool("read_console",args)).content)

if __name__=="__main__":asyncio.run(main())
