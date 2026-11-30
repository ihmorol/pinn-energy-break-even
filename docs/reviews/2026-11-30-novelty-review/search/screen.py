"""Parse raw downloads, deduplicate, apply the per-claim filter and rank for title screening. Usage:
python -I screen.py <raw_dir> <out_dir> <previous_decisions_csv>
"""
import csv
import glob
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-23-scoping-review", "search"))
from local_filter import A1, A2, NN, PDE, CL, CO, EN, BE, norm  # noqa: E402


def _rx(*parts):
    return re.compile("|".join(parts))


DEC = _rx(r"decision (framework|making|support|rule|tree|guide)s?", r"when (to use|should|is it worth)", r"(solver|method|model) selection",
          r"selecti(ng|on of) (a |the )?(solver|method|numerical)", r"guidelines?", r"practical (guidance|recommendation)s?",
          r"recommendations?", r"cost benefit", r"trade ?offs?", r"\bworth\b", r"choos(e|ing) between", r"choice (of|between)")
PRED = _rx(r"a priori", r"cost models?", r"cost (prediction|estimat)", r"predict(s|ing|ed)? (the )?(computational |training )?(cost|break ?even|training time|run ?time)",
           r"performance (model|prediction)s?", r"scaling laws?", r"estimat\w* (of )?(the )?(computational |training )?(cost|break ?even)",
           r"\bpilot\b", r"computational budget")
WARM = _rx(r"initial guess", r"warm(ly)? start", r"precondition", r"hybrid (iterative|solver|numerical|method|approach|scheme)s?",
           r"accelerat\w* (the )?(convergence|iterative|solver)", r"\bhints\b")
IT = _rx(r"iterative", r"multigrid", r"krylov", r"conjugate gradient", r"\bgmres\b", r"newton", r"linear (solver|system)s?", r"jacobi",
         r"gauss seidel")
BENCH = _rx(r"benchmark", r"comparative", r"comparison", r"compar(e|ed|ing) (with|against|to)", r"head to head")
ACC = _rx(r"(accuracy|error|tolerance) (level|target|threshold|requirement)s?", r"different (accuracy|accuracies|tolerances|error)",
          r"cost accuracy", r"accuracy cost", r"pareto", r"equal accuracy", r"matched accuracy", r"same accuracy")

ROUTES = {
    "NC4": lambda t, ns, a1: ns and DEC.search(t) and CL.search(t),
    "NC3": lambda t, ns, a1: ns and CL.search(t) and PRED.search(t) and (BE.search(t) or CO.search(t)),
    "NC5": lambda t, ns, a1: (ns or NN.search(t)) and WARM.search(t) and IT.search(t),
    "NC2": lambda t, ns, a1: a1 and CL.search(t) and BENCH.search(t) and CO.search(t),
    "GC": lambda t, ns, a1: ns and (EN.search(t) or BE.search(t)),
}
WEIGHTS = {
    "NC4": [(DEC, 3), (BE, 2), (EN, 2), (A1, 2), (CL, 1), (CO, 1)],
    "NC3": [(PRED, 3), (BE, 3), (CL, 1), (CO, 1), (A1, 1)],
    "NC5": [(WARM, 3), (IT, 2), (A1, 2), (BE, 2), (CO, 1)],
    "NC2": [(A1, 2), (BENCH, 2), (ACC, 3), (BE, 3), (EN, 2), (CO, 1), (CL, 1)],
    "GC": [(EN, 3), (BE, 3), (A1, 2), (CL, 1)],
}


def routes(title, abstract):
    t = norm(f"{title} . {abstract}")
    a1 = bool(A1.search(t))
    ns = a1 or bool(A2.search(t)) or (bool(NN.search(t)) and bool(PDE.search(t)))
    return [k for k, f in ROUTES.items() if f(t, ns, a1)]


def score(claim, title, abstract):
    t, ti = norm(f"{title} . {abstract}"), norm(title)
    return sum(w * (len(rx.findall(t)) > 0) + w * (len(rx.findall(ti)) > 0) for rx, w in WEIGHTS[claim])


def clean_doi(d):
    d = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", (d or "").strip().lower())
    return d if d.startswith("10.") else ""


def inv(ix):
    return " ".join(t for _, t in sorted((p, t) for t, ps in (ix or {}).items() for p in ps))


def load(raw):
    recs = []
    for path in glob.glob(os.path.join(raw, "s2", "*", "p*.json")):
        q = os.path.basename(os.path.dirname(path))
        for p in json.load(open(path, encoding="utf-8")).get("data", []):
            ext = p.get("externalIds") or {}
            ax = (ext.get("ArXiv") or "").lower()
            recs.append(dict(src="S2", q=q, title=p.get("title") or "", abstract=p.get("abstract") or "", year=str(p.get("year") or ""),
                             doi=clean_doi(ext.get("DOI")) or (f"10.48550/arxiv.{ax}" if ax else ""),
                             venue=(p.get("journal") or {}).get("name") or p.get("venue") or ""))
    for path in glob.glob(os.path.join(raw, "arxiv", "*", "s*.xml")):
        q = os.path.basename(os.path.dirname(path))
        for b in re.findall(r"<entry>(.*?)</entry>", open(path, encoding="utf-8").read(), re.S):
            def tag(n):
                m = re.search(rf"<{n}[^>]*>(.*?)</{n}>", b, re.S)
                return html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else ""
            aid = re.sub(r"v\d+$", "", tag("id").rsplit("/abs/", 1)[-1].lower())
            recs.append(dict(src="arXiv", q=q, title=tag("title"), abstract=tag("summary"), year=tag("published")[:4],
                             doi=clean_doi(tag("arxiv:doi")) or f"10.48550/arxiv.{aid}", venue=tag("arxiv:journal_ref") or "arXiv"))
    oa = [(p, "CH-" + os.path.basename(p).rsplit("_p", 1)[0]) for p in glob.glob(os.path.join(raw, "chase", "*_p*.json"))]
    oa += [(p, os.path.basename(os.path.dirname(p))) for p in glob.glob(os.path.join(raw, "openalex", "*", "p*.json"))]
    for path, q in oa:
        for w in json.load(open(path, encoding="utf-8"))["results"]:
            s = (w.get("primary_location") or {}).get("source") or {}
            recs.append(dict(src="OpenAlex", q=q, title=w.get("display_name") or "", abstract=inv(w.get("abstract_inverted_index")),
                             year=str(w.get("publication_year") or ""), doi=clean_doi(w.get("doi")), venue=s.get("display_name") or ""))
    return recs


def key(r):
    return r["doi"] or re.sub(r"\W+", "", r["title"].lower())[:80] + r["year"]


def main(raw, out, prev_csv):
    os.makedirs(out, exist_ok=True)
    recs = load(raw)
    merged = {}
    for r in recs:
        m = merged.setdefault(key(r), dict(r, qs=set()))
        m["qs"].add(r["q"])
        if len(r["abstract"]) > len(m["abstract"]):
            m["abstract"] = r["abstract"]
    prev = {}
    with open(prev_csv, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            prev[clean_doi(row["link"])] = f'{row["id"]} {row["zone3_decision"]}'
    rows = []
    for m in merged.values():
        chase = any(q.startswith("CH-") for q in m["qs"])
        rs = routes(m["title"], m["abstract"])
        if not rs and not m["abstract"] and chase:
            rs = ["T"]
        if not rs:
            continue
        scores = {c: score(c, m["title"], m["abstract"]) for c in rs if c in WEIGHTS}
        rows.append(dict(doi=m["doi"], year=m["year"], venue=m["venue"][:60], title=m["title"], routes=";".join(rs),
                         best=max(scores.values(), default=0), scores=json.dumps(scores), queries=";".join(sorted(m["qs"])),
                         prev=prev.get(m["doi"], ""), abstract=m["abstract"]))
    rows.sort(key=lambda r: -r["best"])
    with open(os.path.join(out, "kept.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("raw", len(recs), "unique", len(merged), "kept", len(rows))
    for c in WEIGHTS:
        print(c, sum(c in r["routes"].split(";") for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:4])
