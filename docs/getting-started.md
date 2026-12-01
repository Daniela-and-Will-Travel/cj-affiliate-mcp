# Getting started

<!-- markdownlint-disable MD046 -->

## Prerequisites

Use Python 3.11 or later. You need a CJ publisher personal access token, the
Website ID of your promotional property, and a merchant page for a joined
advertiser. Use the link ID from an approved offer if you have it.
[CJ authentication](https://developers.cj.com/authentication/overview)

```bash
python --version
```

## Install

Clone the project and install it from the repository root.
[Installation details](./installation.md)

```bash
git clone https://github.com/Daniela-and-Will-Travel/cj-affiliate-mcp.git
cd cj-affiliate-mcp
python -m venv .venv
```

=== "Windows"

    ```powershell
    .venv\Scripts\python.exe -m pip install .
    ```

=== "macOS / Linux"

    ```bash
    .venv/bin/python -m pip install .
    ```

## First run

1. Make your token available as `CJ_API_TOKEN` through your local secret
   manager or launcher. In Windows Credential Manager you can instead add a
   generic credential with address `cj-affiliate-mcp`, username `publisher`,
   and the personal access token as the password.
2. Run the resolver, replacing the sample destination and IDs with values
   for your own promotional property and offer.

    === "Windows"

        ```powershell
        .venv\Scripts\cj-affiliate.exe "https://merchant.example/a-page" --website-id 12345 --link-id 67890
        ```

    === "macOS / Linux"

        ```bash
        .venv/bin/cj-affiliate "https://merchant.example/a-page" --website-id 12345 --link-id 67890
        ```

3. Read the JSON result. A successful match has `"status": "resolved"` and a
   populated `tracking_url`. See the [fixture result](./api.md#result) for all fields.

## What just happened

The resolver searched CJ for the supplied property and link ID. It can return
an unchanged existing link or a permitted deep link. When it cannot confirm a
link, it returns `portal_required` with a reason.

## Next steps

- [Configure a default Website ID or set up an MCP client](./configuration.md).
- [Interpret portal results and errors](./troubleshooting.md).
