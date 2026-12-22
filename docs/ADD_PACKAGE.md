# Add a future assistant
1. Do not copy private conversation files, exports or client knowledge by default. Review ownership and permission.
2. Choose a stable lowercase slug and version. Create packages/<slug>/source, downloads, manual and README.
3. Put canonical SKILL.md, references, scripts, schemas and neutral examples in source. Create client-appropriate ZIPs rather than assuming one plugin format works everywhere.
4. Include bilingual guides and manual prompts with clearly synthetic example data. Validate files, test deterministic helpers, and record platform smoke tests separately.
5. Register allowed relative document/artifact paths in catalog/packages.json using unique IDs and SHA-256. Do not register secrets or unreviewed content. Run tests and update version/changelog.
6. Open a PR; instructor reviews, merges and creates the versioned release only after rights review.
7. Deploy the approved new snapshot to expose it via the catalog MCP. Existing imported plugins may need a new upload.
