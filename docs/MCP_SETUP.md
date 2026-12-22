# Read-only AI Marketing Toolkit MCP
## Two approaches
1. GitHub's official MCP server can read a published repository. See https://github.com/github/github-mcp-server and https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md. Use the read-only, repos-only configuration and client authorization where supported; official server access is not scoped to this repo alone unless authorization is constrained. Students don't need this for normal downloads.
2. This repository includes a narrower custom MCP server. It serves the allowlisted package registry and text resources from a checked-out snapshot. It does not expose general GitHub access. Updates require deploying a new approved snapshot.

## Tools
- list_packages: list published/prepared entries, version and descriptions.
- get_package(package_id): metadata, supported platforms and document IDs.
- read_document(package_id, document_id): allowlisted prompt, skill instruction or reference document.
- list_artifacts(package_id): names, SHA-256, bytes and repository-relative paths.
- get_artifact(package_id, artifact_id): metadata, not binary bytes. If DOWNLOAD_BASE_URL is configured, it emits a direct download URL to match the checked-out repository content.
The registry currently contains one package. The server does not install plugins or upload/download user data. It does not execute package scripts.

## Local client
Install requirements in the repository virtual environment. For MCP clients supporting stdio, use an absolute path to the Python executable and repository (the command should be run with repository root as the working directory). Example generic MCP configuration, replace paths:

```json
{
  "mcpServers": {
    "ai-marketing-toolkit": {
      "command": "/absolute/path/ai-marketing-toolkit/.venv/bin/python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "/absolute/path/ai-marketing-toolkit"
    }
  }
}
```
Some clients do not honor cwd. In that case run an absolute path to `mcp_server/server.py` via the repository Python instead, or set PYTHONPATH to the repository root. Actual client setup UI varies by product and plan. Local stdio is not a generally reachable URL.

## Hosted remote MCP (future)
Deploy the approved repo snapshot to a service that can run persistent Python and expose HTTPS Streamable HTTP. GitHub Pages serves static pages; it does not execute this server. Run `python -m mcp_server.server --transport streamable-http` on loopback behind a configured TLS reverse proxy. The MCP route is /mcp. This starter is deliberately bound to loopback by default. Configure origin/host checks, access policy (public read-only vs authenticated), rate limits, monitoring and protected deployment; do not expose raw debug or arbitrary routes. Client-specific authentication and remote MCP availability must be verified before sharing an endpoint. There is no live endpoint yet.
Set DOWNLOAD_BASE_URL to an HTTPS base ending at a versioned repo snapshot (e.g. https://raw.githubusercontent.com/OWNER/REPO/COMMIT_SHA); each artifact repository path is appended safely. Ensure downloaded bytes match registered checksums. Without this setting, only metadata/relative paths are returned; students can use GitHub Releases instead.

## Security
Allowlisted registry IDs only. Resolved path must remain inside the repository root. Checksums verified in CI. Text output capped at 256 KB. No write APIs, secrets, arbitrary URLs, source data uploads, Python execution or account access. No OAuth or external auth built in; enforce access in the deployment. Audit the source and verify rights to the specific version before public release.

## Render blueprint
The render.yaml blueprint runs the public read-only snapshot with python -m mcp_server.hosted. Use the assigned HTTPS hostname with /mcp for the connector and /health for status. Only registered distribution files are served under /files. This deployment exposes registered content publicly. Keep private materials out of the repository. No API key is needed. A sleeping service may need time to start.
