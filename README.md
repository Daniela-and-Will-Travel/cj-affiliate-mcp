# CJ Affiliate link resolver and MCP

Resolve a link for a specific merchant page and your CJ promotional property. The resolver searches active CJ links and checks the returned relationship, property, tracking host, merchant domain, and deep-link permission. It returns an exact existing link when available, constructs a same-host deep link where allowed, or returns `portal_required` with the reason.

This is an independent publisher tool for **CJ Affiliate**, using CJ's Link Search API. It does not visit tracking redirects, change CJ account settings, or publish content.

## Local use

Use Python 3.11 or later. Install in an isolated environment with `python -m pip install .`. On Windows, open **Credential Manager → Windows Credentials → Add a generic credential**. Use `cj-affiliate-mcp` as the address, `publisher` as the username, and your CJ personal access token as the password. The CLI and MCP both read that entry as the current Windows user. On other platforms, make your token available as `CJ_API_TOKEN` through your local secret manager or launcher. An explicitly set launcher token takes precedence on Windows too. Set `CJ_WEBSITE_ID` to your promotional property's Website ID, or pass it for each request. Keep personal access tokens out of source files, example configs, and command arguments.

```sh
cj-affiliate "https://merchant.example/a-page" --website-id 12345 --link-id 67890
```

If known, pass the CJ link ID from an approved tracking URL or the advertiser ID. A broad search is bounded and asks for an ID if it cannot establish a complete match.

## Local MCP

Register the installed Python executable with your MCP client as a stdio command, with these arguments. The MCP uses the same credential source as the CLI.

```sh
codex mcp add cj-affiliate -- /absolute/path/to/python -m cj_affiliate_mcp.server
```

The tool is `resolve_cj_link`. Its inputs mirror the CLI and its result contains `status`, `reason`, `destination`, `tracking_url`, `method`, `advertiser_id`, and `link_id`. A `resolved` result can be placed in a sponsored article anchor. A portal result has no tracking URL. Use CJ's generator for unsupported or ambiguous offers. Exact-link checks preserve query values, and the resolver avoids rewriting product-bound tracking links.

Run `python -m unittest discover -s tests -v` in the project environment. The automated tests use synthetic CJ responses.

## CJ references

- [Publisher Link Search API](https://docs.cj.com/docs/linksearch-api)
- [CJ tracking URL examples](https://docs.cj.com/docs/productfeed-api-search)
- [CJ personal access tokens](https://developers.cj.com/authentication/overview)
- [CJ Deep Link Generator](https://junction.cj.com/article/deep-linking-tools-publishers)
