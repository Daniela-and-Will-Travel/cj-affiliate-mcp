# Installation

<!-- markdownlint-disable MD046 -->

## Requirements

- Python 3.11 or later with `pip` and `venv`.
- A source checkout and Git if you need to clone it.
- A CJ publisher token and Website ID to resolve live links.

Installing from source also installs the Model Context Protocol (MCP) runtime,
the XML parser, and the Windows keyring integration where applicable.

## Install from source

From the repository root, create an isolated environment and install the project.

=== "Windows"

    ```powershell
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install .
    ```

=== "macOS / Linux"

    ```bash
    python3 -m venv .venv
    .venv/bin/python -m pip install .
    ```

## Verify the installation

Run the help command in the environment. It prints usage and arguments without
loading credentials.

=== "Windows"

    ```powershell
    .venv\Scripts\cj-affiliate.exe --help
    ```

=== "macOS / Linux"

    ```bash
    .venv/bin/cj-affiliate --help
    ```

```text
usage: cj-affiliate [-h] [--website-id WEBSITE_ID]
```

The full help continues with advertiser, link, and token options.
[Configure a live request](./configuration.md)

## Upgrading

Update the checkout, then reinstall into the same environment. With that
environment active, run the following command.

```bash
python -m pip install --upgrade .
```

## Uninstalling

With the environment active, uninstall the package. Remove the entry from your
MCP client if you registered the server there.

```bash
python -m pip uninstall cj-affiliate-mcp
```
