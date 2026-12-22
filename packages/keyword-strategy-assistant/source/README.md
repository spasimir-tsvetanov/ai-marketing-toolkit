# Keyword Strategy Assistant 2.0

An educational and professional workflow for keyword research, keyword enrichment, SEO mapping, PPC ad group planning, negative keyword review, and Google Ads Editor candidate CSV preparation.

## Quick start

- Download the versioned plugin or skill ZIP from the repository Releases section once release assets are published.
- ChatGPT: if your account has **Plugins > Add ZIP file**, import the plugin ZIP. This creates a separate copy. If your account has **Plugins > Skills > Add > Upload from your computer**, you can instead upload the skill ZIP. Features depend on account and workspace permissions.
- Codex or a compatible agent: use the complete `skills/keyword-strategy-assistant/` folder, preserving the references, templates, scripts and tests. Follow the client-specific skill installation instructions.
- No installation available? Upload the skill ZIP and workbook to a chat with file-processing support and ask the assistant to read SKILL.md and its references, then apply them to your dataset. This is a manual workflow, not an installed skill.
- Excel-only: open `skills/keyword-strategy-assistant/templates/Keyword_Research_Output.xlsx` and follow Start Here.

## Try it

Use `templates/raw_demo.csv` within the skill directory, or your own permitted export. The demo uses fictional office-chair keywords and does not represent measured search volumes.

Suggested prompt: Analyze the uploaded list. Preserve source rows, normalize, deduplicate, classify, enrich and prioritize every keyword. Explain exclusions and negative candidates, structure tightly themed ad groups, and prepare a reviewable working workbook. Do not invent metrics. Prepare paused Editor candidates only after approval and validation against an account export.

## Local processing and tests

From the repository root:

```bash
cd skills/keyword-strategy-assistant
python scripts/keyword_pipeline.py --help
python -m unittest discover -s tests -v
```

The Python script uses the standard library and provides deterministic offline intake and candidate Editor exports. Semantic judgments are an agent workflow, not an automated keyword-data API.

## Safety and limitations

- No direct live Keyword Planner, Semrush, Search Console or Google Ads API integration.
- No verified live Editor import; inspect candidate CSV mappings and review changes before posting in a real account.
- No client files, private workbooks, credentials, or account exports in public commits. Use neutral demo data; never submit real data in Issues.
- Consult the repository owner's chosen license or permission terms before redistribution. This source snapshot does not assign a license.

## Documentation

- [Skill instructions](skills/keyword-strategy-assistant/SKILL.md)
- [Data contract](skills/keyword-strategy-assistant/references/01-data-contract.md)
- [PPC methodology](skills/keyword-strategy-assistant/references/02-ppc.md)
- [SEO and localization](skills/keyword-strategy-assistant/references/03-seo-localization.md)
- [Editor preflight](skills/keyword-strategy-assistant/references/04-editor-qa.md)
- [Workbook](skills/keyword-strategy-assistant/templates/Keyword_Research_Output.xlsx)
