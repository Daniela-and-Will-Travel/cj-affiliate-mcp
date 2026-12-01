# CI/CD

GitHub Actions runs tests and documentation checks. The deploy workflow
publishes the documentation to GitHub Pages.

| Workflow | Trigger | Result |
| --- | --- | --- |
| `test.yml` | Pull request, push to `main`, or manual dispatch | Installs the project and runs the [test suite](./testing.md) on Linux and Windows with Python 3.11 and 3.14. |
| `docs-lint.yml` | Pull request affecting documentation or its lint workflow, or manual dispatch | Runs Markdown lint, a strict MkDocs build, and an external link check. |
| `docs.yml` | Documentation-related push to the default branch, or manual dispatch | Builds with the shared theme and deploys the generated site to Pages. |

For a local preview, see [Contributor setup](./development.md#preview-the-documentation).
The following command checks internal references and builds the site after the
shared dependencies and theme assets have been staged.

```bash
mkdocs build --strict
```

The two documentation workflows call the shared MkDocs repository. Build
dependencies, theme assets, and lint rules come from that repository.
[Shared MkDocs template](https://github.com/willtheorangeguy/mkdocs)
