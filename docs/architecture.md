# Architecture

## Overview

The command-line interface (CLI) and Model Context Protocol (MCP) server share
one resolver. The diagram follows a valid request through that resolver.

```mermaid
flowchart LR
    CLI[CLI] -->|destination and IDs| Resolver[Resolver]
    MCP[MCP tool] -->|destination and IDs| Resolver
    Credentials[Local credential loader] -->|token| Search[Link Search client]
    Resolver -->|property and page filters| Search
    Search -->|HTTPS request| CJ[CJ Link Search]
    CJ -->|XML offers| Search
    Search -->|offers and count| Resolver
    Resolver -->|JSON result| CLI
    Resolver -->|structured result| MCP
```

## Components

### Command-line entry point

`cli.py` parses arguments, selects a token source, and prints the result as
JSON. It writes resolver errors to standard error with exit code `2`.

### MCP server

`server.py` serves `resolve_cj_link` over standard input and output. It maps
resolver errors to tool errors and returns the same result fields as the CLI.

### Credentials

`credentials.py` reads the launcher environment or the current user's Windows
vault. It converts vault provider failures into a generic error message.

### Link Search and resolver

`resolver.py` sends authenticated requests to a fixed CJ endpoint, parses
offers, and validates matches against the supplied destination and Website ID.
It disables redirect following and caps response bodies at 8 MiB.

## Data flow

1. Validate the destination and supplied CJ IDs.
2. Request up to eight pages of 100 offers each. Match joined advertisers
   by the property in the returned tracking link and the merchant host.
3. Prefer an exact page match for a single eligible advertiser. Page
   comparison includes path, query values, and fragment. For an approved
   deep link, preserve allowed tracking parameters and set the `url` value
   to the requested destination.
4. Return `resolved` for a match or `portal_required` for incomplete,
   ambiguous, or ineligible results.

## Directory layout

```text
src/cj_affiliate_mcp/  CLI, server, credentials, and resolver
tests/                 Synthetic fixtures and an opt-in live check
docs/                  Shared source for GitHub and the MkDocs site
.github/workflows/     Tests, documentation lint, and Pages deployment
pyproject.toml         Package metadata, dependencies, and entry points
```

See the [API examples](./api.md) for the input and output at each entry point.
