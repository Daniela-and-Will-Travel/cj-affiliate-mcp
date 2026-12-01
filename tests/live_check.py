"""One-shot live test for a reviewed masked credential broker.

Reads a CJ PAT from stdin. Compares direct library and in-process MCP calls
for specified destinations on one CJ offer. Writes only public link results.
"""

import argparse
import asyncio
import json
import sys
from dataclasses import asdict
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from mcp.shared.memory import create_connected_server_and_client_session

from cj_affiliate_mcp.credentials import load_token
from cj_affiliate_mcp.resolver import CJError, LinkSearch, resolve
from cj_affiliate_mcp.server import create_server


def equivalent(direct, mcp):
    if not mcp or any(direct[field] != mcp.get(field) for field in (
        "status", "destination", "method", "advertiser_id", "link_id"
    )):
        return False
    if direct["status"] != "resolved":
        return direct["tracking_url"] is None and mcp["tracking_url"] is None
    left = urlsplit(direct["tracking_url"])
    right = urlsplit(mcp["tracking_url"])
    return (left.path.split("-")[:3] == right.path.split("-")[:3]
            and parse_qs(left.query, keep_blank_values=True) == parse_qs(right.query, keep_blank_values=True))


async def compare(client, destinations, website_id, link_id):
    server = create_server(lambda: client, default_website_id=website_id)
    checks = {}
    async with create_connected_server_and_client_session(server) as session:
        for destination in destinations:
            direct = asdict(resolve(client, destination, website_id, link_id=link_id))
            result = await session.call_tool("resolve_cj_link", {
                "destination_url": destination, "link_id": link_id,
            })
            data = result.structuredContent
            if result.isError or not equivalent(direct, data):
                raise ValueError("The standalone and MCP results differ.")
            checks[destination] = {"standalone": direct, "mcp": data}
    return checks[destinations[0]] if len(destinations) == 1 else checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination")
    parser.add_argument("website_id")
    parser.add_argument("link_id")
    parser.add_argument("result", type=Path)
    parser.add_argument("--additional-destination", action="append", default=[])
    parser.add_argument("--saved-token", action="store_true", help="Use the configured local token.")
    args = parser.parse_args()
    try:
        token = (load_token() if args.saved_token else
                 sys.stdin.buffer.readline(4098).decode("ascii").rstrip("\r\n"))
        payload = json.dumps(asyncio.run(compare(
            LinkSearch(token), [args.destination, *args.additional_destination], args.website_id, args.link_id
        )), indent=2)
        if token in payload:
            return 1
        with args.result.open("x", encoding="utf-8") as file:
            file.write(payload+"\n")
    except (CJError, ValueError, OSError, ExceptionGroup):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
