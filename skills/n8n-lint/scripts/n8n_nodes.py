#!/usr/bin/env python3
"""n8n_nodes: look up real n8n built-in nodes so you never invent a node type.  Standard library only.

  python3 n8n_nodes.py search slack        # node types whose name or title matches
  python3 n8n_nodes.py show httpRequest    # type string, versions, credentials, parameter names and options
  python3 n8n_nodes.py triggers            # every trigger node
  python3 n8n_nodes.py count

Data comes from node_catalog.json (read from n8n 2.49.6: 572 nodes). Parameter lists are a guide:
names and option values are exact, but some parameters only appear for some versions or modes.
The final test is always to import the workflow and run it.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    for name in ("node_catalog.json",):
        p = os.path.join(HERE, name)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    sys.exit("node_catalog.json not found next to this script")

def match(cat, q):
    q = q.lower().replace(" ", "")
    exact = [k for k in cat if k.lower() == q or k.split(".")[-1].lower() == q]
    if exact:
        return exact
    hits = [k for k, v in cat.items() if q in k.lower().replace(" ", "") or q in v["d"].lower().replace(" ", "")]
    return sorted(hits, key=lambda k: (not k.split(".")[-1].lower().startswith(q), len(k)))

def show(k, v):
    print(k)
    print("  title:      ", v["d"])
    print("  versions:   ", v["v"], "(use the highest unless you have a reason)")
    print("  trigger:    ", "yes" if v["t"] else "no")
    if "i" in v:
        print("  inputs/outputs:", v["i"], "/", v["o"])
    if v.get("c"):
        print("  credentials:", ", ".join(v["c"]))
    if v.get("p"):
        print("  parameters:")
        seen = set()
        for p in v["p"]:
            line = "    " + p[0] + "  (" + p[1] + ")"
            rest = p[2:]
            if "req" in rest:
                line += " required"
            for r in rest:
                if isinstance(r, list):
                    line += "  one of " + json.dumps(r)
                elif isinstance(r, dict):
                    line += "  when " + json.dumps(r)
            if line not in seen:
                seen.add(line); print(line)

def main(a):
    if not a:
        print(__doc__); return 0
    cat = load()
    cmd = a[0]
    if cmd == "count":
        print(len(cat), "nodes"); return 0
    if cmd == "triggers":
        for k, v in sorted(cat.items()):
            if v["t"] or k.split(".")[-1].endswith("Trigger"): print(k, "-", v["d"])
        return 0
    if cmd in ("search", "show") and len(a) > 1:
        q = " ".join(a[1:]); hits = match(cat, q)
        if not hits:
            print("no node matches '%s'" % q); return 1
        if cmd == "search":
            for k in hits[:25]: print(k, "-", cat[k]["d"], "- versions", cat[k]["v"])
            if len(hits) > 25: print("... and", len(hits) - 25, "more")
        else:
            show(hits[0], cat[hits[0]])
            if len(hits) > 1: print("\nother matches:", ", ".join(hits[1:6]))
        return 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
