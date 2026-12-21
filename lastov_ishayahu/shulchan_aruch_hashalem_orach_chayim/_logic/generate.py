"""Generate research coverage and SVG from explicit rules; no halachic inference."""
import json
import subprocess
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
BOOK = ROOT.parent

def matches(case, conditions):
    return all(case.get(k) == v for k, v in conditions.items())

def enumerate_cases(criteria):
    cases = [{}]
    for c in criteria:
        cases = [dict(case, **{c["id"]: v}) for case in cases
                 for v in (c["values"] if matches(case, c.get("when", {})) else [None])]
    return cases

def evaluate(model):
    rows = []
    for case in enumerate_cases(model["criteria"]):
        excluded = any(matches(case, c["conditions"]) for c in model["constraints"] if c.get("status") == "confirmed" and c.get("source"))
        hits = [r for r in model["rules"] if matches(case, r["conditions"])]
        confirmed = [r for r in hits if r.get("status") == "confirmed" and r.get("source") and r.get("scope") == "universal"]
        results = {r["result"] for r in confirmed}
        status = ("inapplicable" if excluded else "conflict" if len(results)>1 else "confirmed" if results else "partial" if hits else "unknown")
        rows.append({"case":case,"status":status,"results":sorted(results),"rules":[r["id"] for r in hits]})
    return rows

def generate(model):
    rows = evaluate(model)
    output = (BOOK / model["output"]).resolve()
    if output.parent != BOOK / "illustrations" or output.suffix != ".svg":
        raise ValueError("Invalid output path")
    counts = Counter(r["status"] for r in rows)
    def q(s):
        return json.dumps(str(s), ensure_ascii=False)
    dot = ["digraph G {", 'graph [rankdir=TB, label='+q(model["title"]+" — "+model["authority"])+', labelloc=t];', 'node [shape=box,fontname="DejaVu Sans"];', 'edge [fontname="DejaVu Sans"];']
    # Each prefix is a distinct path; terminal states preserve complete coverage.
    seen = set()
    for row in rows:
        parent = "root"
        dot.append('root [label="Начало"];') if not seen else None
        prefix = []
        for c in model["criteria"]:
            v = row["case"][c["id"]]
            if v is None:
                continue
            prefix.append(v)
            node = "n_"+"_".join(prefix)
            if node not in seen:
                seen.add(node)
                dot.append(node+" [label="+q(c["label"]+"\n"+v)+"];")
                dot.append(parent+" -> "+node+";")
            parent = node
        color = {"confirmed":"green","conflict":"red","partial":"orange","unknown":"gray","inapplicable":"gray"}[row["status"]]
        dot.append(parent+" [color="+color+",xlabel="+q(row["status"]+(" / "+", ".join(row["results"]) if row["results"] else ""))+"];")
    dot.append("}")
    output.parent.mkdir(exist_ok=True)
    subprocess.run(["dot","-Tsvg","-o",str(output)],input="\n".join(dot),text=True,check=True)
    report = ROOT / (model["id"]+".coverage.json")
    report.write_text(json.dumps({"counts":dict(counts),"cases":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(model["id"],dict(counts))
    return counts["conflict"]

if __name__ == "__main__":
    conflicts = 0
    for path in sorted(ROOT.glob("tochen_*.json")):
        if not path.name.endswith(".coverage.json"):
            conflicts += generate(json.loads(path.read_text(encoding="utf-8")))
    raise SystemExit(bool(conflicts))
