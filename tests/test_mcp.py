import os
import sys
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.shared.memory import create_connected_server_and_client_session

from cj_affiliate_mcp.server import create_server
from test_resolver import BASE, FixtureSearch, PID, TARGET
from urllib.parse import parse_qs, urlsplit


class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_article_destination_via_mcp_protocol(self):
        server = create_server(lambda: FixtureSearch([BASE]), default_website_id=PID)
        async with create_connected_server_and_client_session(server) as client:
            result = await client.call_tool("resolve_cj_link", {"destination_url": TARGET, "link_id": "321"})
        self.assertFalse(result.isError)
        contract = result.structuredContent
        self.assertEqual(contract["status"], "resolved")
        self.assertEqual(parse_qs(urlsplit(contract["tracking_url"]).query)["url"], [TARGET])

    async def test_stdio_server_advertises_tools_without_contacting_cj(self):
        env = {key: value for key, value in os.environ.items() if key not in {"CJ_API_TOKEN", "CJ_WEBSITE_ID"}}
        params = StdioServerParameters(command=sys.executable, args=["-m", "cj_affiliate_mcp.server"], env=env)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
        self.assertEqual([tool.name for tool in tools.tools], ["resolve_cj_link"])
