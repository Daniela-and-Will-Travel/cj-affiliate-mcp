# API

Use the command-line interface (CLI) for shell calls or the Model Context
Protocol (MCP) tool for a local client integration. Both use the Python resolver
and the CJ Link Search application programming interface (API).

## Command line

```bash
cj-affiliate "https://www.booking.com/accommodation/city/is/reykjavik.html" --website-id 987654 --link-id 321
```

The command uses IDs from the test fixture. Substitute your own for a live lookup.
See [configuration](./configuration.md) for credentials and precedence.

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `destination` | URL | Required | Canonical HTTPS merchant page, such as the URL above. |
| `--website-id` | Numeric string | `CJ_WEBSITE_ID` | Promotional property, for example `987654`. |
| `--advertiser-id` | Numeric string | Omitted | Limit the CJ query to this advertiser, for example `432`. |
| `--advertiser-name` | String | Omitted | Filter returned offers by normalized name, for example `Booking.com`. |
| `--link-id` | Numeric string | Omitted | Request this CJ link, for example `321`. |
| `--token-stdin` | Flag | Off | Read a one-time token from a private standard input stream. |

The CLI prints the result below and exits with code `0` for either
`resolved` or `portal_required`. Invalid input, credential errors, and
CJ request errors exit with code `2`.

## MCP tool

Call `resolve_cj_link` over standard input/output (stdio). The required
`destination_url` corresponds to the CLI's `destination` argument.
`website_id`, `advertiser_id`, `advertiser_name`, and `link_id` are optional
string inputs. Supply a Website ID in the call or the server environment.

```json
{
  "destination_url": "https://www.booking.com/accommodation/city/is/reykjavik.html",
  "website_id": "987654",
  "link_id": "321"
}
```

The tool returns structured content with the fields below. Input, credential,
and CJ request errors appear as MCP tool errors.

## Result

Example output from the synthetic CLI and MCP fixtures. Use the
`tracking_url` from your own successful request.

```json
{
  "status": "resolved",
  "reason": "Matched an active CJ Link Search result.",
  "destination": "https://www.booking.com/accommodation/city/is/reykjavik.html",
  "tracking_url": "https://www.tkqlhce.com/click-987654-321?url=https%3A%2F%2Fwww.booking.com%2Faccommodation%2Fcity%2Fis%2Freykjavik.html",
  "method": "deep_link",
  "advertiser_id": "432",
  "link_id": "321"
}
```

`method` is `existing` for an exact CJ-issued link or `deep_link` for a new
destination on an eligible link. A `portal_required` result provides a reason
and sets `tracking_url`, `method`, `advertiser_id`, and `link_id` to `null`.

## CJ Link Search

The client sends `GET /v2/link-search` to `link-search.api.cj.com`. It passes the
token as an `Authorization: Bearer` header and requests `application/xml`.
The request has no body. [CJ Link Search reference](https://docs.cj.com/docs/linksearch-api)

```http
GET /v2/link-search?website-id=987654&advertiser-ids=joined&page-number=1&records-per-page=100&link-id=321 HTTP/1.1
Host: link-search.api.cj.com
Accept: application/xml
Authorization: Bearer synthetic-token
```

This fixture response represents a successful request with zero matching offers.

```xml
<cj-api><links total-matched="0"/></cj-api>
```

For results with offers, the parser reads `advertiser-id`, `advertiser-name`,
`destination`, `clickUrl`, `relationship-status`, and `allow-deep-linking`.
See [troubleshooting](./troubleshooting.md#cj-request-errors) for HTTP error
handling and the [CJ tracking URL examples](https://docs.cj.com/docs/productfeed-api-search)
for tracking link formats.

## Python resolver

The entry points call `resolve` with a `LinkSearch` instance.

::: cj_affiliate_mcp.resolver.resolve

::: cj_affiliate_mcp.resolver.LinkSearch
    options:
      members:
        - page

::: cj_affiliate_mcp.resolver.Resolution
