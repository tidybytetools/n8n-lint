# n8n Lint (free)

**Install in Claude Code:** `git clone https://github.com/tidybytetools/n8n-lint && claude mcp add n8n-lint -- python3 "$PWD/n8n-lint/mcp/server.py"`  
**Use it when you ask:** "Check this n8n workflow for wrong node types."

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/tidybytetools/n8n-lint/blob/main/LICENSE)
[![Tests](https://github.com/tidybytetools/n8n-lint/actions/workflows/test.yml/badge.svg)](https://github.com/tidybytetools/n8n-lint/actions/workflows/test.yml)

A linter and a node lookup for n8n workflow JSON. Catch the mistakes AI agents make before you import the file: invented node names, wrong `typeVersion`, broken connections, a missing `=` in an expression, real keys left in the file.

- `n8n_lint.py`: 27 rules (13 errors, 14 warnings). `--json`, `--strict`, `--list-rules`.
- `n8n_nodes.py`: `search`, `show` and `triggers` over all 572 built-in nodes of n8n 2.49.6, with exact type strings, versions, credentials and parameter names.
- `skills/n8n-lint/SKILL.md`: a skill so Claude Code, Cursor or Codex runs both for you.
- `examples/`: one working workflow.
- `tests/test_lint.py`: checks every rule on a failing file.

Standard library Python 3.9 or newer. No installs, no keys, nothing leaves your computer.

Last tested: Nov 25, 2026 (America/Chicago) with n8n 2.49.6. All tests passed.

## Use

```bash
cd skills/n8n-lint/scripts
python3 n8n_lint.py ../../../examples/
python3 n8n_nodes.py search "google sheets"
python3 n8n_nodes.py show httpRequest
```

Example output:

```
examples/error-alert-repeat-blocker.json: 0 error(s), 0 warning(s)
```


## Use it as an MCP server

Your AI app can call this tool for you. It runs on your computer, reads files only, and sends nothing anywhere.

**One-click (Claude Desktop and other apps that open .mcpb files):** download `n8n-lint-1.1.0.mcpb` from the [latest release](https://github.com/tidybytetools/n8n-lint/releases/latest) and open it. You need Python 3.8 or newer.

**By hand:** clone this repo and add this to your MCP settings (change the path):

```json
{"mcpServers": {"n8n-lint": {"command": "python3", "args": ["/path/to/n8n-lint/mcp/server.py"]}}}
```

Tools it gives your AI app:

- `lint_n8n_workflow`: Check an n8n workflow for problems before import (27 rules).
- `list_n8n_lint_rules`: List every lint rule with its code.
- `search_n8n_nodes`: Find real n8n node types by word.
- `show_n8n_node`: Show one node: type string, versions, credentials, parameters.
- `list_n8n_triggers`: List every trigger node.

It is also listed in the official MCP Registry as `com.tidybytetools/n8n-lint`.

<!-- mcp-name: com.tidybytetools/n8n-lint -->

## Install as an agent skill

```bash
npx skills add tidybytetools/n8n-lint
```

Then ask your agent to lint an n8n workflow file.

## Install as a Claude Code plugin

```
/plugin marketplace add tidybytetools/claude-plugins
/plugin install n8n-lint@tidybytetools
```

## Install (other ways) the skill

Copy `skills/n8n-lint` into `~/.claude/skills/` (Claude Code) or `~/.cursor/skills/` (Cursor), then start a new session and say: "Lint my n8n workflow".

## Limits

It checks structure, names, versions, connections, expressions and secrets. It does not run the workflow, and it cannot know if your API key is right. Community nodes and nodes newer than 2.49.6 show as unknown (E006).

## Want the rest?

The paid **n8n Builder Kit for Claude Code** adds a builder skill with a Python workflow builder, a review skill, a debug skill that reads failed runs, 7 reference pages, 3 slash commands and 12 prompts: https://tidybyte.gumroad.com/l/n8n-builder-kit-claude-code

## License

MIT. Made by Tidy Byte Tools: https://tidybytetools.com
