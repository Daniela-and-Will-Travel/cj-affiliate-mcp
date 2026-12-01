"""One-shot live test for a reviewed masked credential broker.

Reads a CJ PAT from stdin. Compares direct library and in-process MCP calls
for one specified article destination. Writes only public link results.
"""

import argparse
import asyncio
import json
import sys
from dataclasses import asdict
from pathlib import Path

from mcp.shared.memory import create_connected_server_and_client_session

from cj_affiliate_mcp.resolver import CJError, LinkSearch, resolve
from cj_affiliate_mcp.server import create_server


async def compare(client, destination, website_id, link_id):
    direct = asdict(resolve(client, destination, website_id, link_id=link_id))
    server = create_server(lambda: client, default_website_id=website_id)
    async with create_connected_server_and_client_session(server) as session:
        result = await session.call_tool("resolve_cj_link", {"destination_url": destination, "link_id": link_id})
    data = result.structuredContent
    if result.isError or data != direct:
        raise ValueError("The standalone and MCP results differ.")
    return {"standalone": direct, "mcp": data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination")
    parser.add_argument("website_id")
    parser.add_argument("link_id")
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    try:
        token = sys.stdin.buffer.readline(4098).decode("ascii").rstrip("\r\n")
        payload = json.dumps(asyncio.run(compare(
            LinkSearch(token), args.destination, args.website_id, args.link_id
        )), indent=2)
        if token in payload:
            return 1
        with args.result.open("x", encoding="utf-8") as file:
            file.write(payload+"\n")
    except (CJError, ValueError, OSError):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
