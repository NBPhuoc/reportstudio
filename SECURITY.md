# Public repository and security

The toolkit and synthetic fixtures are public. Keep production workspaces outside the checkout. Do not commit client reports, confidential source assets, real context/receipt files, previews, native documents, credentials, MCP configuration, or local environment records. Use synthetic, licensed examples only. A private imported ChatGPT plugin is distinct from the public source repository.

Before committing, inspect staged filenames and diffs (including JSON and SVG); .gitignore is a convenience, not a security boundary. Review repository history and enable GitHub secret scanning/push protection where available. If a credential was exposed, revoke/rotate it immediately; removing a current file does not remove it from history or forks. Never store tokens in prompts or context JSON. Do not expose DesignCraft control endpoints to the network.

For suspected vulnerabilities or accidental disclosure, contact the maintainer privately (GitHub private vulnerability reporting if enabled). Do not post secrets or confidential examples in public issues.
