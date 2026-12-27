"""Values that only the tables use, from the run records and with the number format of make_w1.py. Run from the repository root."""
import csv, json, re, sys, tomllib
from pathlib import Path
sys.path.insert(0, "paper/lncs/figures/src")
from make_w1 import number
R, REC, V = Path("experiments/w1-rerun"), Path("experiments/records"), {}
load = lambda p: json.loads(Path(p).read_text(encoding="utf8"))
for p in sorted(R.glob("*-analyze/analysis.json")):
    path = load(REC / f"{p.parent.name}.json")["config_path"]; units = tomllib.loads(Path(path).read_text(encoding="utf8"))["analysis"]["read_units"]
    t, s = re.search(r"-analyze-([\d.]+)-([a-z]+)-", path).groups(); t = {"0.01": "1", "0.001": "0.1"}[t]; c = load(p)["cells"][0]
    for u, key, b in (("J", "J", c["active_devices"]["J"]), ("J", "B", c["J"]), ("s", "s", c["s"])):
        if u not in units: continue
        V[f"{key}-{t}-{s}-sc"] = number(b["s_c"]); V[f"{key}-{t}-{s}-nmax"] = f"{b['n_measured_max']:,}".replace(",", "{,}")
        if b["outcome"] == "indistinguishable": V[f"{key}-{t}-{s}-lo"] = number(b["lo"], 2)
        if b["outcome"].startswith("crossing"): V.setdefault(f"width-{t}", []).append(100 * max(1 - b["lo"] / b["n_star"], b["hi"] / b["n_star"] - 1))
    if "J" in units:
        own, one = c["active_devices"]["J"], c["attempts_only"]["J"]["s_p"]
        V |= {f"sp-{t}": number(own["s_p"]), f"kj-{t}-one": number(one / 1e3), f"kj-{t}-ref": number(own["s_p"] / 1e3), f"kj-{t}-seeds": number((own["s_p"] + 2 * one) / 1e3), f"kj-{t}-earlier": number(c["with_earlier_search"]["J"]["s_p"] / 1e3)}
mean = {}
for r in csv.DictReader(open(R / "runs.csv", encoding="utf8")):
    if m := re.match(r"gate-(\w+)-([\d.]+)-(.*)", r["step"]):
        t = {"0.01": "1", "0.001": "0.1"}[m[2]]; cfg = tomllib.loads(Path(load(REC / f"{r['run_id']}.json")["config_path"]).read_text(encoding="utf8"))
        mean.setdefault((t, m[1]), []).append(100 * float(re.search(r"mean (\S+) over", r["notes"])[1])); g = cfg.get("classical") if m[1] != "pinn" else cfg["pinn"]
        V[f"grid-{t}-{m[1]}"] = r"\times".join(map(str, g.get("n_cells") or g["query_cells"]))
        if m[1] != "pinn" and "rtol" in g: V.setdefault(f"tol-{t}-{m[1]}", set()).add(g["rtol"])
for (t, s), x in mean.items(): V[f"mean-{t}-{s}"] = number(max(x), 2)
print({k: v for k, v in V.items() if k.startswith(("width", "tol"))})
V = {k: v for k, v in V.items() if not k.startswith("tol") and not k.startswith("width")}
Path("paper/lncs/w1-table-values.tex").write_text("% Made by figures/src/make_table_values.py from experiments/w1-rerun; do not edit.\n" + "".join(f"\\expandafter\\def\\csname w1@x-{k}\\endcsname{{{v}}}\n" for k, v in sorted(V.items())), encoding="utf8")
