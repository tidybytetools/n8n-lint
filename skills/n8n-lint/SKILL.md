---
name: n8n-lint
description: Use before importing, sharing or activating an n8n workflow JSON file, or when an AI agent has just written one. Runs n8n_lint.py (27 rules) and looks up real node names and versions with n8n_nodes.py so agents stop inventing node types.
---

# n8n lint

Check an n8n workflow file before it goes into n8n. The scripts are in `scripts/` next to this file. Standard library Python only.

## Steps

1. Run the linter: `python3 scripts/n8n_lint.py path/to/workflow.json` (or a folder of files).
2. Fix every **error** (E codes). They will break the import or the run.
3. Read every **warning** (W codes). Fix it, or tell the user why it stays.
4. If the linter says `unknown node type`, look the node up: `python3 scripts/n8n_nodes.py search <word>`, then `python3 scripts/n8n_nodes.py show <name>` for the exact type, versions and parameter names. Never write a node type from memory.
5. Re-run the linter until it shows `0 error(s)`.
6. Say what was not checked: the linter reads structure. It does not run the workflow.

## Useful options

- `--strict` makes warnings fail too (good for CI).
- `--json` prints machine-readable findings.
- `--list-rules` prints all 27 rules.

## Rules

- Do not edit the linter to hide a finding.
- Do not invent node types, parameters or typeVersions.
- Never paste a real key into a workflow. Use a credential.
