# GitHub repository and contributions

The canonical public toolkit repository is https://github.com/NBPhuoc/reportstudio.

## Install or update the toolkit

For installation, copy the one-prompt setup instruction in [README.md](README.md). The agent clones or reuses the toolkit and provisions a separate local publishing workspace. Public HTTPS clone access does not require GitHub authentication.

For maintenance or an authorized contribution, clone the toolkit into a dedicated checkout:

```sh
git clone https://github.com/NBPhuoc/reportstudio.git
cd reportstudio
git status --short
```

If you already have a checkout, verify its origin, branch, current commit and working tree before updating. Do not overwrite local changes or force push. Use a separate branch or fork for proposed changes and open a pull request if authorized. Authentication is needed only for operations requiring it (such as pushing to an authorized repository).

## Public-source hygiene

Keep the toolkit checkout separate from the production workspace. Before every commit, inspect staged files and diffs. Never commit client reports, source documents, proprietary images, project contexts containing confidential information, local capability records, private configuration, credentials or tokens. Check repository history for previously committed sensitive material; ignoring a file does not remove it from history.

Do not assume that public visibility grants a software license. Confirm the maintainer's permissions and any third-party asset/software license before redistribution. If reporting a bug, include only sanitized diagnostics, OS/architecture and relevant versions.

## Changes to the toolkit

Preserve the shared context protocol, stable IDs, revision lineage, source/asset checks and explicit approval gates. Test portable logic with the workspace Python environment:

```text
<venv-python> -m unittest discover -s tests -v
```

Run native DesignCraft and client smoke tests on the target OS before claiming support. Keep platform-specific examples conditional and use discovered paths and ports in actual commands.

For a new installation, return to the [one-prompt quick start](README.md#quick-start--one-prompt).
