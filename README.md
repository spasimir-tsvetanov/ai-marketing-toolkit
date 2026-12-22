# AI Marketing Toolkit
A versioned teaching and professional knowledge repository by Spasimir Tsvetanov, PhD.

## Choose a package
| Package | Version | Status |
|---|---|---|
| [Keyword Strategy Assistant](packages/keyword-strategy-assistant/) | 2.0.0 | Available |

This repository is designed to add future assistants independently. No other custom GPT has been recreated in this starter. Students can use downloads and manuals without installing MCP. The owner controls publication, rights and versions.

## Layout
- `packages/<slug>/source/`: canonical skill, plugin metadata, scripts, reference material, templates and tests.
- `packages/<slug>/downloads/`: distribution assets, platform-specific archives and bilingual illustrated instructions.
- `packages/<slug>/manual/`: no-install prompts, demonstrative files and rubric.
- `catalog/packages.json`: allowlisted machine-readable package registry, version, document/artifact IDs and checksums.
- `mcp_server/`: read-only catalog MCP server.
- `tests/`: registry integrity and actual MCP stdio protocol tests.
- `docs/`: contributor and deployment notes.

## Distribution
Download the classroom files from the package page. Use the no-install kit in any AI chat. Installation options depend on account and platform. The remote MCP server requires separate hosting; local MCP is supported. No license terms have been selected by the owner.

## Test locally
From this root, Python 3.11+:
```bash
python -m venv .venv
# Activate environment; Windows: .venv\Scripts\activate; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m unittest discover -s packages/keyword-strategy-assistant/source/skills/keyword-strategy-assistant/tests -v
python -m mcp_server.server
```
The last command starts the local stdio MCP server, normally launched by an MCP client instead of manually. See [deployment and client setup](docs/MCP_SETUP.md). Stdio server needs no credentials; remote HTTP hosting and client compatibility must be arranged separately.

## Ownership
This repository contains only the educational keyword package at present. The initial skill is educational/review only; never post Google Ads changes. The MCP server serves metadata and approved text only, not client uploads, execution, account writes or arbitrary files.
