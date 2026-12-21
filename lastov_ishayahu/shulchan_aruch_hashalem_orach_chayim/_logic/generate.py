"""Generate research coverage and SVG from explicit rules; no halachic inference."""
import json
import hashlib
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

def proof_graph(model):
    """Validate explicit provenance; never infer halachic entailment."""
    nodes = {}
    for kind in ("rules", "constraints"):
        for entry in model[kind]:
            ident = entry["id"]
            if ident in nodes:
                raise ValueError("Duplicate proof ID: " + ident)
            nodes[ident] = dict(entry, kind=kind)
    visiting, complete = set(), {}
    def visit(ident):
        if ident in visiting:
            raise ValueError("Cyclic proof: " + ident)
        if ident in complete:
            return complete[ident]
        if ident not in nodes:
            raise ValueError("Missing proof dependency: " + ident)
        visiting.add(ident)
        n = nodes[ident]
        deps = n.get("depends_on", [])
        parents = [visit(d) for d in deps]
        source = n.get("source")
        direct = isinstance(source, dict) and all(source.get(k) for k in ("reference", "quotation", "url"))
        grounded = (direct or bool(deps)) and all(parents)
        valid = bool(grounded and n.get("status") == "confirmed" and n.get("reasoning") and n.get("interpretation"))
        visiting.remove(ident)
        complete[ident] = valid
        return valid
    for ident in nodes:
        visit(ident)
    return nodes, complete

def proof_closure(ids, nodes):
    seen = set()
    def walk(ident):
        if ident not in seen:
            seen.add(ident)
            for dep in nodes[ident].get("depends_on", []):
                walk(dep)
    for ident in ids:
        walk(ident)
    return sorted(seen)

def review_graph(model, nodes):
    """Approval is bound to the exact rule, criteria and transitive dependencies."""
    approvals = model.get("reviews", {})
    fingerprints, states = {}, {}
    def visit(ident):
        if ident in fingerprints:
            return fingerprints[ident]
        n = nodes[ident]
        payload = {"node": n, "criteria": model["criteria"], "authority": model["authority"],
                   "dependencies": [visit(d) for d in n.get("depends_on", [])]}
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        fingerprints[ident] = digest
        review = approvals.get(ident, {})
        state = review.get("status", "draft")
        if state not in ("draft", "approved", "work_needed", "rejected"):
            raise ValueError("Invalid review status: " + ident)
        if state == "approved":
            if review.get("fingerprint") != digest or any(states[d] != "approved" for d in n.get("depends_on", [])):
                state = "stale"
            elif not review.get("reviewer") or not review.get("confirmation"):
                raise ValueError("Approval requires reviewer and confirmation: " + ident)
        states[ident] = state
        return digest
    for ident in nodes:
        visit(ident)
    return fingerprints, states

def evaluate(model):
    nodes, valid = proof_graph(model)
    fingerprints, reviews = review_graph(model, nodes)
    rows = []
    for case in enumerate_cases(model["criteria"]):
        exclusions = [c for c in model["constraints"] if matches(case, c["conditions"]) and valid[c["id"]] and reviews[c["id"]] == "approved" and c.get("scope") == "universal"]
        excluded = bool(exclusions)
        hits = [r for r in model["rules"] if matches(case, r["conditions"])]
        pending_constraints = [c for c in model["constraints"] if matches(case, c["conditions"])]
        confirmed = [r for r in hits if valid[r["id"]] and reviews[r["id"]] == "approved" and r.get("scope") == "universal"]
        results = {r["result"] for r in confirmed}
        status = ("conflict" if excluded and results else "inapplicable" if excluded else "conflict" if len(results)>1 else "confirmed" if results else "partial" if hits or pending_constraints else "unknown")
        rows.append({"case":case,"status":status,"results":sorted(results),"rules":[r["id"] for r in hits+pending_constraints], "applied":[r["id"] for r in confirmed+exclusions], "proof":proof_closure([r["id"] for r in confirmed+exclusions], nodes)})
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
    # Intern identical suffixes, including evidence IDs and epistemic status.
    # Shared unknown suffixes mean identical research state, not equal law.
    labels = {"yes":"Да","no":"Нет","fine":"Мелко","coarse":"Крупно",
              "major":"Сильное ухудшение","taste":"Потеря вкуса","none":"Нет ухудшения"}
    states = {"confirmed":"Подтверждено","conflict":"Противоречие",
              "partial":"Частично исследовано","unknown":"Не исследовано",
              "inapplicable":"Неприменимо"}
    colors = {"confirmed":"green","conflict":"red","partial":"orange",
              "unknown":"gray","inapplicable":"gray"}
    intern = {}
    def node(key, attrs):
        if key not in intern:
            name = "n"+str(len(intern))
            intern[key] = name
            dot.append(name+" ["+attrs+"];")
        return intern[key]
    def build(group, depth):
        if depth == len(model["criteria"]):
            row = group[0]
            key = ("terminal", row["status"], tuple(row["results"]), tuple(sorted(row["rules"])), tuple(sorted(row["applied"])), tuple(row["proof"]))
            label = states[row["status"]]
            if row["results"]:
                label += "\\n"+", ".join(row["results"])
            if row["rules"]:
                label += "\\n"+", ".join(sorted(row["rules"]))
            return node(key, "label="+q(label.replace("\\n","\n"))+",color="+colors[row["status"]])
        c = model["criteria"][depth]
        buckets = {}
        for row in group:
            buckets.setdefault(row["case"][c["id"]], []).append(row)
        if list(buckets) == [None]:
            return build(group, depth+1)
        edges = tuple((v, build(g, depth+1)) for v,g in buckets.items())
        key = ("decision", c["id"], edges)
        fresh = key not in intern
        name = node(key, "shape=diamond,label="+q(c["label"]))
        if fresh:
            for v,target in edges:
                dot.append(name+" -> "+target+" [label="+q(labels.get(v,v)) +"];")
        return name
    root = build(rows, 0)
    dot.append('start [label="Начало",shape=oval];')
    dot.append("start -> "+root+";")
    dot.append('legend [shape=note,label='+q("Общие ветви отражают одинаковое состояние исследования, а не доказанное равенство законов.\\nКомбинаций: "+str(len(rows)))+'];')
    dot.append("}")
    output.parent.mkdir(exist_ok=True)
    subprocess.run(["dot","-Tsvg","-o",str(output)],input="\n".join(dot),text=True,check=True)
    report = ROOT / (model["id"]+".coverage.json")
    nodes, validity = proof_graph(model)
    fingerprints, reviews = review_graph(model, nodes)
    previous = json.loads(report.read_text(encoding="utf-8")) if report.exists() else {}
    old = previous.get("fingerprints", {})
    changes = {"added": sorted(fingerprints.keys()-old.keys()),
               "removed": sorted(old.keys()-fingerprints.keys()),
               "modified": sorted(k for k in fingerprints.keys() & old.keys() if fingerprints[k]!=old[k]),
               "review_changed": sorted(k for k in reviews if reviews[k]!=previous.get("reviews", {}).get(k)),
               "previous_counts": previous.get("counts", {}), "current_counts": dict(counts)}
    old_cases = {json.dumps(r["case"], sort_keys=True): r for r in previous.get("cases", [])}
    changes["changed_cases"] = [{"before":old_cases.get(json.dumps(r["case"],sort_keys=True)), "after":r}
                                for r in rows if old_cases.get(json.dumps(r["case"],sort_keys=True)) != r]
    report.write_text(json.dumps({"counts":dict(counts),"cases":rows,"proof_nodes":nodes,
                                  "proof_validity":validity,"fingerprints":fingerprints,
                                  "reviews":reviews,"changes":changes},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(model["id"],dict(counts))
    return counts["conflict"]

if __name__ == "__main__":
    conflicts = 0
    for path in sorted(ROOT.glob("tochen_*.json")):
        if not path.name.endswith(".coverage.json"):
            conflicts += generate(json.loads(path.read_text(encoding="utf-8")))
    raise SystemExit(bool(conflicts))
