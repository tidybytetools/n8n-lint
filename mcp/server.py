"""n8n-lint MCP server: check n8n workflow JSON and look up real n8n nodes.

Standard library only. Run:  python3 mcp/server.py
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mcp_stdio import Server  # noqa: E402

VERSION = "1.1.0"
CANDIDATES = [HERE, os.path.join(HERE, "..", "skills", "n8n-lint", "scripts")]
SCRIPTS = next((p for p in CANDIDATES if os.path.exists(os.path.join(p, "n8n_lint.py"))), HERE)
PAID = "https://tidybyte.gumroad.com/l/n8n-builder-kit-claude-code"


def run(script, args, timeout=60):
    p = subprocess.run([sys.executable, os.path.join(SCRIPTS, script)] + args,
                       capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


srv = Server("n8n-lint", VERSION, instructions=(
    "Use search_n8n_nodes and show_n8n_node before writing an n8n workflow, so every node type, "
    "version and parameter name is real. Run lint_n8n_workflow on the JSON before you hand it over. "
    "Node data comes from n8n 2.49.6 (572 built-in nodes). Full builder kit: " + PAID))


@srv.tool("lint_n8n_workflow",
          "Check an n8n workflow for problems before import: unknown node types, broken connections, "
          "missing credentials, empty Code nodes and 27 rules in all. Pass the workflow JSON as text, "
          "or a path to a .json file or a folder of them. Returns JSON findings per file.",
          {"type": "object", "properties": {
              "workflow_json": {"type": "string", "description": "The workflow JSON as text."},
              "path": {"type": "string", "description": "Path to a workflow .json file or a folder."},
              "strict": {"type": "boolean", "description": "Treat warnings as failures.", "default": False}},
           "additionalProperties": False},
          title="Lint an n8n workflow")
def lint(workflow_json=None, path=None, strict=False):
    if not workflow_json and not path:
        return "Give workflow_json or path.", True
    tmp = None
    try:
        if workflow_json:
            fd, tmp = tempfile.mkstemp(suffix=".json", prefix="workflow-")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(workflow_json)
            target = tmp
        else:
            target = os.path.expanduser(path)
            if not os.path.exists(target):
                return "No file or folder at %s" % target, True
        args = ["--json"] + (["--strict"] if strict else []) + [target]
        code, out = run("n8n_lint.py", args)
        if tmp:
            out = out.replace(json.dumps(tmp)[1:-1], "workflow_json")
        return out, code == 2
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


@srv.tool("list_n8n_lint_rules", "List every rule the linter checks, with its code (E = error, W = warning).",
          {"type": "object", "properties": {}, "additionalProperties": False}, title="List lint rules")
def rules():
    code, out = run("n8n_lint.py", ["--list-rules"])
    return out, code != 0


@srv.tool("search_n8n_nodes", "Find real n8n built-in node types whose name or title matches a word, like 'slack' or 'http'.",
          {"type": "object", "properties": {"query": {"type": "string", "description": "A word to search for."}},
           "required": ["query"], "additionalProperties": False}, title="Search n8n nodes")
def search(query):
    code, out = run("n8n_nodes.py", ["search", query])
    return out, False


@srv.tool("show_n8n_node", "Show one n8n node: exact type string, versions, credentials, parameter names and allowed options.",
          {"type": "object", "properties": {"node": {"type": "string", "description": "Node name or type, like 'httpRequest' or 'n8n-nodes-base.slack'."}},
           "required": ["node"], "additionalProperties": False}, title="Show an n8n node")
def show(node):
    code, out = run("n8n_nodes.py", ["show", node])
    return out, False


@srv.tool("list_n8n_triggers", "List every n8n trigger node (the nodes that can start a workflow).",
          {"type": "object", "properties": {}, "additionalProperties": False}, title="List trigger nodes")
def triggers():
    code, out = run("n8n_nodes.py", ["triggers"])
    return out, code != 0


def main():
    srv.run()


if __name__ == "__main__":
    main()
