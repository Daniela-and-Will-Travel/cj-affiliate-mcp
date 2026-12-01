# Testing

From the repository root, run the standard library test suite in the
environment where the project is installed.

```bash
python -m unittest discover -s tests -v
```

The tests cover offer matching, CJ request and response handling, credential
lookup, command-line JSON output, and the Model Context Protocol (MCP)
interface. They use synthetic CJ responses and mock credential reads. A
stdio smoke test starts the installed server and lists its tools. The
Windows keyring backend test runs on Windows.

## Live check

`tests/live_check.py` compares direct resolution with an in-process MCP call
against CJ. The test runner discovers the synthetic suite. To run the live
script explicitly, configure your local token and substitute real values for
the destination, Website ID, and link ID.

```bash
python tests/live_check.py "https://merchant.example/a-page" 12345 67890 cj-live-results.json --saved-token
```

Choose a new output filename. When the standalone and MCP results agree,
the script writes both results to that file. Omitting `--saved-token`
makes the script read a token from private standard input. See
[configuration](./configuration.md) for saved token sources.
