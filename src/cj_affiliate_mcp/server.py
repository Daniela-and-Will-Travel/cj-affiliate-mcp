"""Expose CJ publisher link resolution to local MCP clients over stdio."""

import os

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from .credentials import load_token
from .resolver import CJError, LinkSearch, Resolution, resolve


def create_server(client_factory=None, default_website_id=None):
    server = FastMCP("CJ Affiliate Links", log_level="WARNING")
    if client_factory is None:
        client_factory = lambda: LinkSearch(load_token())

    @server.tool()
    def resolve_cj_link(
        destination_url: str, website_id: str | None = None, advertiser_id: str | None = None,
        advertiser_name: str | None = None, link_id: str | None = None,
    ) -> Resolution:
        """Find a joined CJ publisher link for an exact HTTPS merchant page.

        Supply the promotional property Website ID unless configured locally.
        A known CJ Link ID or Advertiser ID narrows the search. If result status
        is portal_required, no eligible link was confirmed and no URL should be
        presented as affiliate tracking.
        """
        try:
            result = resolve(
                client_factory(), destination_url,
                website_id or default_website_id or os.environ.get("CJ_WEBSITE_ID", ""),
                advertiser_id=advertiser_id, advertiser_name=advertiser_name, link_id=link_id,
            )
        except CJError as error:
            raise ToolError(str(error)) from None
        return result

    return server


def main():
    create_server().run(transport="stdio")


if __name__ == "__main__":
    main()
