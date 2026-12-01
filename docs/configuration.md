# Configuration

<!-- markdownlint-disable MD046 -->

## Precedence

The command-line interface (CLI) reads the token from private standard input
when you pass `--token-stdin`. Otherwise, the CLI and Model Context Protocol
(MCP) server read a nonempty `CJ_API_TOKEN` first, then the current user's
generic credential on Windows.

The Website ID comes from `--website-id` in the CLI or a nonempty
`website_id` in an MCP call, then from `CJ_WEBSITE_ID` for the installed
entry points. Website, advertiser, and link IDs must contain 1–20 ASCII digits.

## Environment variables

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `CJ_API_TOKEN` | String | Unset | A CJ personal access token injected by a local secret manager or launcher. The resolver accepts 1–4096 printable ASCII characters without spaces. |
| `CJ_WEBSITE_ID` | String | Unset | Website ID of your promotional property, for example `12345`. |

A missing or malformed token raises a credential error. A missing Website ID
or a nonnumeric ID raises an input error.
[Troubleshooting](./troubleshooting.md)

## Windows Credential Manager

Open **Credential Manager**, select **Windows Credentials**, then select
**Add a generic credential**. Enter these values as the Windows user who runs
the CLI or MCP client.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| Internet or network address | String | — | Use `cj-affiliate-mcp`. |
| User name | String | — | Use `publisher`. |
| Password | String | — | Enter the CJ personal access token issued to your publisher account. |

## Examples

Set the default Website ID in the shell running the CLI or launching the MCP
client. Replace the sample ID and set up the token beforehand.

=== "Windows"

    ```powershell
    $env:CJ_WEBSITE_ID = "12345"
    .venv\Scripts\cj-affiliate.exe "https://merchant.example/a-page" --link-id 67890
    ```

=== "macOS / Linux"

    ```bash
    export CJ_WEBSITE_ID=12345
    .venv/bin/cj-affiliate "https://merchant.example/a-page" --link-id 67890
    ```

### Local MCP server

Register the absolute path to the installed environment's Python executable in
your client as a standard input/output (stdio) command. Set the argument array
to `["-m", "cj_affiliate_mcp.server"]`. This example registers it from the
checkout on Windows.

```powershell
codex mcp add cj-affiliate -- (Resolve-Path .venv\Scripts\python.exe).Path -m cj_affiliate_mcp.server
```

The launcher can supply `CJ_API_TOKEN` to the server process, or the server can
read the Windows credential. Keep the token out of checked-in configuration and
command-line arguments. Check the tool and sample call in the
[API reference](./api.md#mcp-tool).
