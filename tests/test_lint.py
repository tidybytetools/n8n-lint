#!/usr/bin/env python3
"""Tests for n8n Lint (free). Standard library only.   python3 tests/test_lint.py"""
import copy, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = os.path.join(ROOT, "skills", "n8n-lint", "scripts")
sys.path.insert(0, SC)
import n8n_lint  # noqa: E402

fails = 0
def check(name, cond, extra=""):
    global fails
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + str(extra)))
    fails += 0 if cond else 1

def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

d = json.load(open(os.path.join(ROOT, "examples", "error-alert-repeat-blocker.json")))
def codes(x): return {f["code"] for f in n8n_lint.lint(x)}
def mut(fn):
    x = copy.deepcopy(d); fn(x); return x
def node(x, name): return next(n for n in x["nodes"] if n["name"] == name)
check("example is clean", n8n_lint.lint(d) == [], n8n_lint.lint(d))
cases = {
    "E002": mut(lambda x: x.__setitem__("nodes", [])),
    "E003": mut(lambda x: node(x, "Normalise error").pop("typeVersion")),
    "E004": mut(lambda x: x["nodes"].append(copy.deepcopy(node(x, "Normalise error")))),
    "E005": mut(lambda x: node(x, "Normalise error").__setitem__("id", node(x, "Config")["id"])),
    "E006": mut(lambda x: node(x, "Normalise error").__setitem__("type", "n8n-nodes-base.chatgpt")),
    "E007": mut(lambda x: node(x, "Normalise error").__setitem__("typeVersion", 99)),
    "E008": mut(lambda x: x["connections"]["Normalise error"]["main"][0].append({"node": "Ghost", "type": "main", "index": 0})),
    "E009": mut(lambda x: x["connections"].__setitem__("Config", {"main": [{"node": "Normalise error"}]})),
    "E010": mut(lambda x: node(x, "Send to webhook")["parameters"].__setitem__("jsonBody", "={{ JSON.stringify({a: 1}) }")),
    "E011": mut(lambda x: node(x, "Send to webhook")["parameters"].__setitem__("url", "={{ $('Nope').first().json.u }}")),
    "E012": mut(lambda x: node(x, "Normalise error")["parameters"].__setitem__("jsCode", "  ")),
    "E013": mut(lambda x: node(x, "Send to webhook")["parameters"].__setitem__("url", "https://x.example/?key=" + "sk-" + "a1b2c3d4e5f6g7h8i9j0k1l2m3")),
    "W020": mut(lambda x: [x["nodes"].remove(node(x, "Manual Trigger")), x["nodes"].remove(node(x, "Error Trigger")), x["connections"].pop("Manual Trigger"), x["connections"].pop("Error Trigger")]),
    "W021": mut(lambda x: (x["nodes"].append({"parameters": {}, "id": "zz1", "name": "Island", "type": "n8n-nodes-base.noOp", "typeVersion": 1, "position": [900, 0]}),
                           x["nodes"].append({"parameters": {}, "id": "zz2", "name": "Island 2", "type": "n8n-nodes-base.noOp", "typeVersion": 1, "position": [1100, 0]}),
                           x["connections"].__setitem__("Island", {"main": [[{"node": "Island 2", "type": "main", "index": 0}]]}))),
    "W022": mut(lambda x: x["nodes"].append({"parameters": {}, "id": "zz1", "name": "Lonely", "type": "n8n-nodes-base.noOp", "typeVersion": 1, "position": [900, 300]})),
    "W023": mut(lambda x: node(x, "Send to webhook")["parameters"].__setitem__("url", "https://x.example/{{ $json.id }}")),
    "W024": mut(lambda x: node(x, "Normalise error")["parameters"].__setitem__("jsCode", "const fs = require('fs'); return [];")),
    "W025": mut(lambda x: node(x, "Normalise error")["parameters"].__setitem__("jsCode", "const a = 1;")),
    "W026": mut(lambda x: (x["nodes"].append({"parameters": {"httpMethod": "POST", "path": "p", "options": {}}, "id": "wh", "name": "Hook", "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": [-200, 200], "webhookId": "abc"}),
                           x["connections"].__setitem__("Hook", {"main": [[{"node": "Config", "type": "main", "index": 0}]]}))),
    "W027": mut(lambda x: node(x, "Send to webhook")["parameters"].__setitem__("options", {})),
    "W028": mut(lambda x: (x["nodes"].append({"parameters": {"httpMethod": "GET", "path": "p", "options": {}}, "id": "wh", "name": "Hook", "type": "n8n-nodes-base.webhook", "typeVersion": 2, "position": [-200, 200]}),
                           x["connections"].__setitem__("Hook", {"main": [[{"node": "Config", "type": "main", "index": 0}]]}))),
    "W029": mut(lambda x: node(x, "Send to webhook").__setitem__("credentials", {"httpHeaderAuth": {"id": "Xk29dj3Lq", "name": "My key"}})),
    "W030": mut(lambda x: node(x, "Normalise error").__setitem__("position", node(x, "Config")["position"])),
    "W031": mut(lambda x: x["nodes"].remove(node(x, "Read me"))),
    "W032": mut(lambda x: x.__setitem__("pinData", {"Normalise error": [{"json": {"a": 1}}]})),
    "W033": mut(lambda x: node(x, "Normalise error").__setitem__("disabled", True)),
}
for code, wf in cases.items():
    got = codes(wf)
    check("lint %s fires on its fixture" % code, code in got, sorted(got))
# no false alarms: the clean one stays clean after harmless edits
check("clean workflow stays clean", codes(d) == set())
# E006 suggests a close name
sug = [f for f in n8n_lint.lint(cases["E006"]) if f["code"] == "E006"][0]["message"]
check("E006 suggests close node names", "Did you mean" in sug, sug)
# E001 and exit codes through the CLI
with tempfile.TemporaryDirectory() as t:
    bad = os.path.join(t, "bad.json"); open(bad, "w").write("{not json")
    code, out = run([os.path.join(SC, "n8n_lint.py"), bad])
    check("CLI: invalid JSON gives E001 and exit 1", code == 1 and "E001" in out, out)
    ok = os.path.join(t, "ok.json"); json.dump(d, open(ok, "w"))
    code, out = run([os.path.join(SC, "n8n_lint.py"), ok])
    check("CLI: clean file exits 0", code == 0 and "0 error(s), 0 warning(s)" in out, out)
    warn = os.path.join(t, "warn.json"); json.dump(cases["W027"], open(warn, "w"))
    check("CLI: warning exits 0 normally", run([os.path.join(SC, "n8n_lint.py"), warn])[0] == 0)
    check("CLI: --strict makes warnings fail", run([os.path.join(SC, "n8n_lint.py"), "--strict", warn])[0] == 1)
    code, out = run([os.path.join(SC, "n8n_lint.py"), "--json", ok]); check("CLI: --json parses", isinstance(json.loads(out), dict))
    check("CLI: missing file exits 1 with E001", run([os.path.join(SC, "n8n_lint.py"), os.path.join(t, "nope.json")])[0] == 1)
check("every rule in --list-rules has a fixture or is covered", all(r in cases or r == "E001" for r in n8n_lint.RULES), [r for r in n8n_lint.RULES if r not in cases])

# ---------- node lookup
code, out = run([os.path.join(SC, "n8n_nodes.py"), "show", "httpRequest"])
check("n8n_nodes show httpRequest", code == 0 and "n8n-nodes-base.httpRequest" in out and "4.2" in out and "genericAuthType" in out, out[:300])
code, out = run([os.path.join(SC, "n8n_nodes.py"), "search", "google sheets"])
check("n8n_nodes search google sheets", "n8n-nodes-base.googleSheets" in out, out)
code, out = run([os.path.join(SC, "n8n_nodes.py"), "show", "slack"])
check("n8n_nodes show slack lists credentials and operations", "slackApi" in out and "operation" in out, out[:200])
check("n8n_nodes unknown node exits 1", run([os.path.join(SC, "n8n_nodes.py"), "show", "zzzznope"])[0] == 1)
code, out = run([os.path.join(SC, "n8n_nodes.py"), "triggers"]); check("n8n_nodes triggers lists webhook", "n8n-nodes-base.webhook" in out)
cat = json.load(open(os.path.join(SC, "node_catalog.json")))
check("catalog has 500+ nodes with versions", len(cat) > 500 and all(v["v"] for v in cat.values()), len(cat))

print("\n%d failed" % fails)
sys.exit(1 if fails else 0)
