# Troubleshooting

The command-line interface prints errors to standard error. The Model Context
Protocol (MCP) server reports the same messages as tool errors.

## Credentials and input

| Message | What to check |
| --- | --- |
| `Supply a valid CJ personal access token.` | Check the token source for a blank value, whitespace, or non-ASCII characters. Re-enter the token in your secret manager. |
| `Add a Windows generic credential named cj-affiliate-mcp with username publisher.` | Create the entry for the Windows account that runs the program, or supply the token through the launcher. |
| `Could not read the CJ token from Windows Credential Manager.` | Check that the running Windows account can access its vault. A launcher token takes precedence. |
| `Make the CJ token available as CJ_API_TOKEN through your local secret manager.` | Pass the token into the process environment from your secret manager or launcher. |
| `Supply a numeric CJ website ID.` | Use the numeric Website ID of the promotional property. To override the default, pass `--website-id 12345` or set the MCP `website_id` input. |
| `Supply a numeric CJ advertiser ID.` or `Supply a numeric CJ link ID.` | Supply the optional IDs as decimal digits, or omit the corresponding option. |
| `Use a canonical HTTPS merchant page without credentials or a custom port.` | Use the public merchant destination URL with the `https://` scheme and the default HTTPS port. |

See [configuration](./configuration.md) for the token sources and their priority.

## CJ request errors

| Message | What to check |
| --- | --- |
| `CJ did not accept the personal access token.` | CJ returned HTTP 401. Check the token with CJ and update the active token source. |
| `CJ denied access to the specified publisher property.` | CJ returned HTTP 403. Check that the property belongs to the publisher account associated with the token. |
| `CJ Link Search is rate-limited. Try again later.` | CJ returned HTTP 429. Wait before retrying and narrow the lookup with a known link ID. |
| `CJ Link Search returned HTTP` followed by a status code | CJ returned another HTTP status, which the resolver includes in the error. |
| `Could not reach CJ Link Search over HTTPS.` | Check network connectivity to `link-search.api.cj.com`, then retry. |
| `CJ returned an unreadable Link Search response.` | The XML could not be parsed or was rejected. If retrying produces the same result, report the message without including your token or response body. |

## Portal results

A `portal_required` result includes a reason and a null tracking URL.

- **Search limit reached.** Retry with a known CJ advertiser or link ID.
- **Several joined advertisers match.** Specify the advertiser or offer you intend to use.
- **No eligible tracking link.** Check the joined relationship, property, destination,
  and deep-link permission in CJ. Review the offer in the signed-in generator.
  [CJ Deep Link Generator](https://junction.cj.com/article/deep-linking-tools-publishers)
