import unittest,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parents[1]
class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio_protocol(self):
        params=StdioServerParameters(command=sys.executable,args=["-m","mcp_server.server"],cwd=str(ROOT))
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                tools=await session.list_tools()
                self.assertEqual({t.name for t in tools.tools},{"list_packages","get_package","read_document","list_artifacts","get_artifact"})
                res=await session.call_tool("list_packages",{})
                self.assertFalse(res.isError)
                res=await session.call_tool("read_document",{"package_id":"keyword-strategy-assistant","document_id":"prompts-bg"})
                self.assertFalse(res.isError)
                res=await session.call_tool("read_document",{"package_id":"keyword-strategy-assistant","document_id":"../../README.md"})
                self.assertTrue(res.isError)
