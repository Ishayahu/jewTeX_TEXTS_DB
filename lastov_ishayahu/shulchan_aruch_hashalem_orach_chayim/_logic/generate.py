"""Generate research coverage and SVG from explicit rules; no halachic inference."""
import json
import hashlib
import subprocess
from pathlib import Path
from collections import Counter
from itertools import permutations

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
    for kind in ("rules", "constraints", "statements"):
        for entry in model.get(kind, []):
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
        payload = {"node": n, "criteria": model["criteria"], "authority": model["authority"], "opinions": model.get("opinions", {}), "adopted_opinion": model.get("adopted_opinion"),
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
    opinions = model.get("opinions", {})
    policy = model.get("adopted_opinion")
    if opinions:
        for rule in model["rules"]:
            if rule.get("opinion") not in opinions:
                raise ValueError("Unknown opinion: " + rule["id"])
        if policy and (policy["opinion"] not in opinions or policy["statement"] not in nodes
                       or nodes[policy["statement"]]["kind"] != "statements"):
            raise ValueError("Invalid adopted opinion")
    def approved(r):
        return valid[r["id"]] and reviews[r["id"]] == "approved"
    def outcome(hits):
        accepted = [r for r in hits if approved(r)]
        full = [r for r in accepted if r.get("scope") == "universal"]
        results = sorted({r["result"] for r in full})
        return {"status": "conflict" if len(results)>1 else "confirmed" if results else "partial" if hits else "unknown",
                "results": results, "rules": [r["id"] for r in hits],
                "candidates": [{"id":r["id"],"result":r["result"],"scope":r.get("scope"),
                                "review":reviews[r["id"]]} for r in hits if reviews[r["id"]] != "rejected"],
                "approved_scoped": [r["id"] for r in accepted if r.get("scope") != "universal"],
                "applied": [r["id"] for r in full],
                "proof": proof_closure([r["id"] for r in accepted], nodes)}
    rows = []
    for case in enumerate_cases(model["criteria"]):
        exclusions = [c for c in model["constraints"] if matches(case, c["conditions"]) and approved(c) and c.get("scope") == "universal"]
        hits = [r for r in model["rules"] if matches(case, r["conditions"]) and reviews[r["id"]] != "rejected"]
        pending = [c for c in model["constraints"] if matches(case, c["conditions"]) and reviews[c["id"]] != "rejected"]
        layers = {k: outcome([r for r in hits if r["opinion"] == k]) for k in opinions}
        chosen = None
        if opinions:
            if policy and approved(nodes[policy["statement"]]):
                chosen = policy["opinion"]
            effective = layers[chosen] if chosen else outcome([])
        else:
            effective = outcome(hits)
        results = effective["results"]
        applied = effective["applied"] + [r["id"] for r in exclusions]
        if chosen and effective["applied"]:
            applied.append(policy["statement"])
        status = ("conflict" if exclusions and results else "inapplicable" if exclusions else
                  "conflict" if effective["status"] == "conflict" else "confirmed" if results else
                  "partial" if hits or pending else "unknown")
        row = {"case":case,"status":status,"results":results,"rules":[r["id"] for r in hits+pending],
               "applied":applied,"proof":proof_closure(applied,nodes)}
        if opinions:
            row["opinions"] = layers
            row["adopted_opinion"] = chosen
        practical = [n for n in nodes.values() if n.get("practical_result") and approved(n) and matches(case,n["conditions"])]
        if practical:
            row["practical"] = [{"id":n["id"],"result":n["practical_result"],"scope":n["scope"]} for n in practical]
        rows.append(row)
    return rows

def independence_proofs(model, group, criterion, nodes, validity, reviews):
    """Only explicit, approved, universally scoped independence statements."""
    values = {row["case"][criterion["id"]] for row in group}
    if None in values or values != set(criterion["values"]) or len(values) < 2:
        return []
    return sorted(n["id"] for n in nodes.values()
                  if n["kind"] == "statements"
                  and n.get("independent_criterion") == criterion["id"]
                  and n.get("scope") == "universal"
                  and isinstance(n.get("conditions"), dict)
                  and criterion["id"] not in n["conditions"]
                  and validity[n["id"]] and reviews[n["id"]] == "approved"
                  and all(matches(row["case"], n["conditions"]) for row in group))

def generate(model):
    rows = evaluate(model)
    nodes, validity = proof_graph(model)
    fingerprints, reviews = review_graph(model, nodes)
    reductions = []
    unresolved_skips = []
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
        if depth == len(order):
            row = group[0]
            # A scoped practical conclusion can supersede the display of earlier
            # opinion layers only with explicit approved independence evidence.
            # The full opinion history remains in coverage.json.
            practical = row.get("practical", [])
            independent = {n.get("independent_criterion") for n in nodes.values()
                           if n.get("scope") == "universal" and validity[n["id"]]
                           and reviews[n["id"]] == "approved"
                           and matches(row["case"], n.get("conditions", {}))}
            if practical and {"loss", "known"} <= independent:
                row = dict(row, opinions={}, rules=[], applied=[], proof=[], results=[])
            key = ("terminal", row["status"], tuple(row["results"]), tuple(sorted(row["rules"])), tuple(sorted(row["applied"])), tuple(row["proof"]), json.dumps(row.get("opinions", {}), sort_keys=True), row.get("adopted_opinion"), json.dumps(row.get("practical", []), sort_keys=True))
            label = states[row["status"]]
            if row["results"]:
                label += "\\n"+", ".join(row["results"])
            if row.get("opinions"):
                for opinion, layer in row["opinions"].items():
                    candidates = layer["candidates"]
                    if candidates:
                        label += "\\n" + model["opinions"][opinion]["label"] + ": " + "; ".join(
                            r["result"] + " [" + r["id"] + ", " + r["review"] + "]" for r in candidates)
            elif row["rules"]:
                label += "\\n"+", ".join(sorted(row["rules"]))
            for p in row.get("practical", []):
                label += "\\n" + p["result"] + " [" + p["id"] + "]"
            return node(key, "label="+q(label.replace("\\n","\n"))+",color="+colors[row["status"]])
        c = order[depth]
        buckets = {}
        for row in group:
            buckets.setdefault(row["case"][c["id"]], []).append(row)
        if list(buckets) == [None]:
            return build(group, depth+1)
        edges = tuple((v, build(g, depth+1)) for v,g in buckets.items())
        if len({target for _, target in edges}) == 1:
            proofs = independence_proofs(model, group, c, nodes, validity, reviews)
            if proofs:
                reductions.append({"criterion": c["id"], "proof": proof_closure(proofs, nodes),
                                   "cases": [r["case"] for r in group]})
                return edges[0][1]
            unresolved_skips.append({"criterion": c["id"], "target": edges[0][1], "cases": [r["case"] for r in group]})
            return edges[0][1]
        key = ("decision", c["id"], edges)
        fresh = key not in intern
        name = node(key, "shape=diamond,label="+q(c["label"]))
        if fresh:
            for v,target in edges:
                dot.append(name+" -> "+target+" [label="+q(labels.get(v,v)) +"];")
        return name
    header = dot[:]
    best = None
    for order in permutations(model["criteria"]):
        positions = {c["id"]: i for i, c in enumerate(order)}
        if any(positions[k] >= positions[c["id"]] for c in order for k in c.get("when", {})):
            continue
        intern.clear()
        reductions.clear()
        unresolved_skips.clear()
        dot[:] = header
        root = build(rows, 0)
        reachable = {root}
        edges_by_source = {}
        for line in dot:
            if " -> " in line:
                source, rest = line.split(" -> ", 1)
                edges_by_source.setdefault(source, []).append(rest.split(" ", 1)[0])
        stack = [root]
        while stack:
            for target in edges_by_source.get(stack.pop(), []):
                if target not in reachable:
                    reachable.add(target)
                    stack.append(target)
        score = (len(reachable), sum(len(x['cases']) for x in unresolved_skips), -len(reductions))
        if best is None or score < best[0]:
            best = (score, list(order), root, dot[:], reductions[:], reachable, unresolved_skips[:])
    score, order, root, lines, saved_reductions, reachable, saved_skips = best
    dot[:] = [line for line in lines if not line.startswith("n") or line.startswith("node ") or line.split(" ", 1)[0] in reachable]
    reductions[:] = saved_reductions
    unresolved_skips[:] = saved_skips
    annotations = {}
    for item in unresolved_skips:
        if item['target'] in reachable:
            annotations.setdefault(item['target'], set()).add(item['criterion'])
    for i, (target, ids) in enumerate(sorted(annotations.items())):
        label = 'Влияние не установлено:\n' + '\n'.join(c['label'] for c in order if c['id'] in ids)
        dot.append('note'+str(i)+' [shape=note,style=dashed,label='+q(label)+'];')
        dot.append('note'+str(i)+' -> '+target+' [style=dashed,arrowhead=none,constraint=false];')
    dot.append('start [label="Начало",shape=oval];')
    dot.append("start -> "+root+";")
    dot.append('legend [shape=note,label='+q("Общие ветви отражают одинаковое состояние исследования, а не доказанное равенство законов.\\nКомбинаций: "+str(len(rows)))+'];')
    dot.append("}")
    output.parent.mkdir(exist_ok=True)
    subprocess.run(["dot","-Tsvg","-o",str(output)],input="\n".join(dot),text=True,check=True)
    report = ROOT / (model["id"]+".coverage.json")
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
                                  "reviews":reviews,"reductions":reductions,"unresolved_skips":unresolved_skips,"optimized_order":[c["id"] for c in order],"reachable_nodes":score[0],"opinions":model.get("opinions", {}), "adopted_opinion":model.get("adopted_opinion"), "changes":changes},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(model["id"],dict(counts))
    return counts["conflict"] + sum(layer["status"] == "conflict" for row in rows for layer in row.get("opinions", {}).values())

if __name__ == "__main__":
    conflicts = 0
    for path in sorted(ROOT.glob("tochen_*.json")):
        if not path.name.endswith(".coverage.json") and path.name != "tochen_principles.json":
            conflicts += generate(json.loads(path.read_text(encoding="utf-8")))
    raise SystemExit(bool(conflicts))
