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
            key = ("terminal", row["status"], tuple(row["results"]), tuple(sorted(row["rules"])))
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
    report.write_text(json.dumps({"counts":dict(counts),"cases":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(model["id"],dict(counts))
    return counts["conflict"]

if __name__ == "__main__":
    conflicts = 0
    for path in sorted(ROOT.glob("tochen_*.json")):
        if not path.name.endswith(".coverage.json"):
            conflicts += generate(json.loads(path.read_text(encoding="utf-8")))
    raise SystemExit(bool(conflicts))
