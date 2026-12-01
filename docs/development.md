# Contributor setup

<!-- markdownlint-disable MD046 -->

Install from a checkout in editable mode so source changes take effect in the
installed entry points. Run the command from the repository root with your
virtual environment active. [Virtual environment setup](./installation.md)

```bash
python -m pip install -e .
```

Run the [test suite](./testing.md) before submitting a change. The
[architecture](./architecture.md) page maps the entry points to the resolver.

## Preview the documentation

With your virtual environment active, clone the shared MkDocs repository
alongside this checkout. From this project's root, run the preview script.
It stages the shared theme and installs the documentation dependencies if
`mkdocs` is missing.

=== "Windows"

    ```powershell
    git clone https://github.com/willtheorangeguy/mkdocs.git ../mkdocs
    ../mkdocs/scripts/docs-serve.ps1
    ```

=== "macOS / Linux"

    ```bash
    git clone https://github.com/willtheorangeguy/mkdocs.git ../mkdocs
    bash ../mkdocs/scripts/docs-serve.sh
    ```

Open the local address printed by the script. Follow the shared writing guide
in `docs/docs.instructions.md` when adding pages.
