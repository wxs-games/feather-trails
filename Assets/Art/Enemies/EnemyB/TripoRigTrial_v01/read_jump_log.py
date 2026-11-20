import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params=StdioServerParameters(command='C:/uv-mcp/uvx.exe',args=['--from','mcpforunityserver==10.3.0','mcp-for-unity','--transport','stdio'])
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            await session.call_tool('set_active_instance',{'instance':'Weixin@6e422031'})
            result=await session.call_tool('read_console',{'action':'get','types':['log'],'filter_text':'TRIPO_TEST_','count':20})
            print(result.content)
asyncio.run(main())
