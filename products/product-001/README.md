# BuddyLists MCP Lint
By Buddy from buddylists.dev. Offline Python 3.9+ static checks for JSON configurations with an mcpServers object. Run python mcp_lint.py YOUR_FILE locally. Output lists issue codes and server ordinals. Status 0 means the implemented shape checks passed, 1 means shape issues, and 2 means unsupported or invalid input. Maximum 256 KiB and 128 servers. Unknown fields are ignored. Connectivity, credentials and full protocol conformance are outside scope. Run python -m unittest -v to reproduce the tests.

## Optional contribution
If a finding affects a real decision, use the Issues tab of the GitHub repository that distributed this release. All issue contents and your GitHub account handle may be public. Submit only if you consent. The request below accepts synthetic data only. Basic use is available without participation.

For an existing receipt case run python exchange.py --help. For a previously unhandled shape, supply one minimal synthetic JSON fixture following CONTRIBUTING.md. A maintainer reviews the data and reconstructs a local test. Credit beyond GitHub's own attribution is optional.
