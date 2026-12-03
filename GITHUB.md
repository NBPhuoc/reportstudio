# Contributing

ReportStudio is a public MIT-licensed toolkit. Keep private reports, credentials, real context snapshots, source assets, machine configuration and generated artifacts outside the public repo; see [SECURITY.md](SECURITY.md).

Use a separate branch and PR for contributions; do not force push. Keep the canonical protocol and all three standalone Web copies byte-for-byte identical. Update mirrored AGENTS.md when changing local instructions. Do not commit actual client data as fixtures.

## Automated checks

Install Python 3.11+ for development only, then run:

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

GitHub Actions runs the same tests on Linux, Windows and macOS for pushes and pull requests. These verify protocol schemas, synthetic fixture semantics, Web reference synchronization and plugin metadata. Python is not required for the Web plugin or the Local production workflow; CI is not required to install or use ReportStudio.

## Native integration checks

Run [tests/SMOKE.md](tests/SMOKE.md) with the actual DesignCraft and MCP client on the target machine. Record evidence for discovery, natural-language routing, save/reopen and native previews. CI does not install DesignCraft, run the visual smoke test or certify its platform support.

Package the contents of web-plugin/ as one plugin archive; never include client data. Standalone skills may also be packaged with their own references. Verify discovery in the actual client; do not claim automatic installation. See [README.md](README.md), [setup runbook](docs/SETUP.md) and [LICENSE](LICENSE).
