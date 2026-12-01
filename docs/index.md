# CJ Affiliate link resolver and MCP

Resolve a link for a specific merchant page and your CJ promotional property.
This independent publisher tool runs locally from the command line or a Model
Context Protocol (MCP) client. It uses the CJ Link Search application programming
interface (API).

## Key features

- Scope a search by promotional property, advertiser, or link ID.
- Reuse a tracking link that already points to the exact page, including its query values.
- Build a same-host deep link for an eligible offer.
- Return a reason for reviewing an ambiguous or unsupported offer in CJ.

## Quick start

From a checkout with the package installed and a token configured, run the
resolver with your own destination and IDs. See [Getting started](./getting-started.md)
for setup and an example result.

```bash
cj-affiliate "https://merchant.example/a-page" --website-id 12345 --link-id 67890
```

## Where to next

<div class="grid cards" markdown>

- **[Installation](./installation.md)**

    Install from source and check the command line entry point.

- **[Configuration](./configuration.md)**

    Set up credentials, the promotional property, and the local MCP server.

- **[API](./api.md)**

    Look up command flags, tool inputs, and result fields.

- **[Troubleshooting](./troubleshooting.md)**

    Find a fix for an error or follow up on a portal result.

- **[Development](./development.md)**

    Set up a checkout, run tests, and preview the site.

</div>

## Support

Report an issue with the message and the steps that produced it. Keep your
personal access token private.
[GitHub issues](https://github.com/Daniela-and-Will-Travel/cj-affiliate-mcp/issues/new/choose)
