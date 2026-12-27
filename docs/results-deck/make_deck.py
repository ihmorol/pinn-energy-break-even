"""Makes the results deck. Blue is the solver, orange the PINN, yellow the main point, coral "never" or a warning.

1. python docs/results-deck/make_deck.py scene     writes outputs/results-deck/scene.json and its pictures
2. python SKILL/scripts/sketch.py build outputs/results-deck/scene.json --draft     (SKILL: the sketch-explainer skill)
3. python docs/results-deck/make_deck.py finish    sets the font, writes the PPTX, PDF and notes (needs PowerPoint)

W1 numbers come from the value files of the paper, which are made from the run records.
"""
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIG, WORK = ROOT / "paper/lncs/figures", ROOT / "outputs/results-deck"
V = {}
for f in ("w1-values.tex", "w1-table-values.tex"):
    V |= {k: v.replace("{,}", ",") for k, v in re.findall(r"csname w1@(\S+?)\\endcsname\{(.*)\}", (ROOT / "paper/lncs" / f).read_text("utf-8"))}


def v(key):
    """A value of the paper; millions are written as a word."""
    s = V[key]
    n = s.replace(",", "")
    return f"{int(n) / 1e6:g} million" if n.isdigit() and int(n) >= 1_000_000 else s


ST = []
def station(title, items, beats): ST.append({"title": title, "items": items, "beats": beats})
def card(i, x, y, t, n="", w=420, h=190, **k): return {"id": i, "type": "card", "x": x, "y": y, "w": w, "h": h, "title": t, **({"note": n} if n else {}), **k}
def chip(i, x, y, t, **k): return {"id": i, "type": "chip", "x": x, "y": y, "text": t, **k}
def stamp(i, x, y, t, **k): return {"id": i, "type": "stamp", "x": x, "y": y, "text": t, **k}
def text(i, x, y, w, t, **k): return {"id": i, "type": "text", "x": x, "y": y, "w": w, "text": t, **k}
def bar(i, x, y, w, h, fill): return {"id": i, "type": "bar", "x": x, "y": y, "w": w, "h": h, "fill": fill}
def img(i, x, y, w, h, s): return {"id": i, "type": "image", "x": x, "y": y, "w": w, "h": h, "src": f"img/{s}.png"}
def arr(i, a=None, b=None, p=None): return {"id": i, "type": "arrow", **({"points": p} if p else {"from": a, "to": b})}
def b(say, *show, src=None): return {"say": say, "caption": say.split(". ")[0], "do": [{"show": s} for s in show], **({"source": src} if src else {})}


RUN = "experiments/w1-rerun; paper Tables 6 and 7"
NEVER = {"never": "coral", "cannot tell": "paper"}
TITLE = "Reaching the Energy and Computational Break-Even Point Between PINNs and Classical Solvers"


def stations():
    station("Our study", [
        text("t", 160, 200, 1600, TITLE, size=66, bold=True, align="center"),
        text("a", 160, 500, 1600, "Ikramul Hasan Moral, Samiur Rahman Omlan, Nahid Hassan, Md. Motaharul Islam", size=32, align="center", color="muted"),
        card("c1", 80, 620, "Question", "Is the training worth it?", w=410, h=170, fill="paper"), card("c2", 530, 620, "Method", "Change only the solver", w=410, h=170, fill="paper"),
        card("c3", 980, 620, "Results", "Energy and time", w=410, h=170, fill="paper"), card("c4", 1430, 620, "Answer", "And four rules", w=410, h=170, fill="yellow"),
        arr("e1", "c1", "c2"), arr("e2", "c2", "c3"), arr("e3", "c3", "c4")],
      [b("This is our study of PINNs and classical solvers. First the question, then the method, the results and the answer.", "c1", "e1", "c2", "e2", "c3", "e3", "c4")])

    station("The question", [
        arr("ax", p=[[110, 800], [1110, 800]]), arr("ay", p=[[110, 800], [110, 170]]), text("tx", 610, 822, 500, "number of queries", size=30, color="muted", align="right"), text("ty", 135, 160, 300, "total energy", size=30, color="muted"),
        arr("cl", p=[[112, 796], [980, 250]]), chip("cn", 900, 172, "solver", fill="blue", icon="cpu"), arr("pl", p=[[112, 520], [1000, 440]]), chip("pn", 135, 555, "PINN", fill="orange", icon="brain"),
        stamp("be", 610, 520, "Break-even", fill="yellow"), chip("dr", 480, 712, "a drawing, not measured data", fill="paper"),
        card("s", 1200, 170, "Classical solver", "No training. It solves again for every query", w=640, h=150, fill="blue", icon="cpu"), card("p", 1200, 345, "PINN", "Trained once from the heat equation, then it answers each query", w=640, h=175, fill="orange", icon="brain"),
        card("q", 1200, 545, "One query", "New cooling goes in, one full temperature map comes out", w=640, h=150), card("nv", 1200, 720, "If a PINN query costs more", "the lines never meet", w=640, h=150, fill="coral")],
      [b("A chip designer needs many temperature maps. One query is one new cooling setting in, and one full map out. A classical solver solves again for every query.", "q", "s", "cl", "cn", src="paper Sec. 1"),
       b("A PINN is trained once from the heat equation. So it starts with a high cost, and then every query adds a little.", "p", "pn", "pl", src="paper Sec. 1"),
       b("Where the lines meet is the break-even point. We ask after how many queries the PINN covers its training energy. If its query costs more, the lines never meet.", "be", "nv", src="paper Eq. 4")])

    gaps = [("Solver never improved step by step", "One solver, run in five ways"), ("Energy not measured for both", "CPU and GPU energy, and time"), ("Tuning and failures not counted", "Both are counted"), ("Accuracy often not equal", "Same target for both methods"), ("No tested answer before training", "Short check first, then we measure")]
    station("The gaps", [text("l", 80, 135, 800, "Earlier studies in our table", size=38, bold=True), text("r", 1040, 135, 800, "Our study", size=38, bold=True)]
        + [card(f"l{k}", 80, 200 + k * 116, a, w=800, h=96, fill="panel") for k, (a, _) in enumerate(gaps)] + [card(f"r{k}", 1040, 200 + k * 116, c, w=800, h=96, fill="yellow") for k, (_, c) in enumerate(gaps)] + [arr(f"w{k}", f"l{k}", f"r{k}") for k in range(5)]
        + [stamp("m", 470, 800, "We keep the network and change only the solver", fill="yellow")],
      [b("The break-even formula is already known. But published numbers go from about 70 queries to more than a million, and we cannot tell if the network or the solver is the reason.", *[f"l{k}" for k in range(5)], src="paper Tables 1, 2 and 10; winkler2026, zhang2026"),
       b("Our study answers each gap. The main idea is that we keep the same trained network and change only the solver.", *sum([[f"w{k}", f"r{k}"] for k in range(5)], []), "m", src="paper Table 2")])

    station("The chip", [
        img("m", 60, 130, 900, 620, "chip-model"), img("c", 980, 130, 880, 620, "chip-cooling"),
        card("i", 80, 770, "In: 2 numbers", "cooling at the top and bottom", w=560, h=115, fill="yellow"), card("o", 680, 770, "Out: 571,256 points", "temperature rise in the entire chip", w=560, h=115, fill="yellow"), card("h", 1280, 770, "Hottest point", "8.8 K to 21.9 K above the air", w=560, h=115, fill="orange")],
      [b("This is our test chip, W1. It is 1 millimetre wide, with three layers and ten small heat sources. Heat leaves only through the top and the bottom.", "m", src="paper Fig. 3"),
       b("When the cooling changes, the entire map changes. Here is the same cut at four cooling settings. The hottest point goes from 8.8 to 21.9 kelvin above the air.", "c", "i", "o", "h", src="paper Fig. 4")])

    station("The method", [
        card("b1", 60, 150, "1 Chip", "practice chip W0, then W1; targets 1% and 0.1%", w=560, h=170, ghost=True), card("b2", 680, 150, "2 One solver, five ways", "each step removes one weakness", w=560, h=170, fill="blue", ghost=True), card("b3", 1300, 150, "3 Short check", "one solver query, one query of an untrained network", w=560, h=170, fill="yellow", ghost=True),
        card("b4", 1300, 410, "4 Train the PINN", "from the heat equation, three random starts", w=560, h=170, fill="orange", ghost=True), card("b5", 680, 410, "5 Accurate enough?", "the worst of 20 new cooling pairs decides", w=560, h=170, fill="yellow", ghost=True), card("no", 60, 410, "No", "no break-even point, report the errors", w=560, h=170, fill="coral", ghost=True),
        card("b6", 680, 670, "Yes: measure queries", "energy and time, forward and backward", w=560, h=170, ghost=True), card("b7", 60, 670, "Break-even point", "extra setup ÷ saving per query, once for each step", w=560, h=170, fill="yellow", ghost=True), card("pc", 1300, 670, "One PC", "Ryzen 7 7700, RTX 3070, energy counters", w=560, h=170, icon="device-laptop"),
        arr("a1", "b1", "b2"), arr("a2", "b2", "b3"), arr("a3", "b3", "b4"), arr("a4", "b4", "b5"), arr("a5", "b5", "no"), arr("a6", "b5", "b6"), arr("a7", "b6", "b7")],
      [b("We fix the chip and two error targets, 1 percent and 0.1 percent. Then we run one solver in five ways, and a short check says what to expect.", "b1", "a1", "b2", "a2", "b3", src="paper Fig. 2"),
       b("Only then we train the PINN, three times. Both methods must pass the same accuracy check, and the worst of 20 new cooling pairs decides.", "a3", "b4", "a4", "b5", "a5", "no", src="paper Sec. 3.3"),
       b("Then we measure many queries on one PC and calculate the break-even point. We repeat this for each of the five ways. The full diagram is in the backup slides.", "pc", "a6", "b6", "a7", "b7", src="paper Algorithm 2, Sec. 4.1")])

    ways = [("1 Fine grid", f"{V['cells-1-fine']} cells, builds everything again"), ("2 Matched", "cheapest grid that meets the target"), ("3 Reuse", "keeps what the cooling does not change"), ("4 Stored map", "also starts from one solved map"), ("5 Direct", "many small problems, no iteration")]
    station("Five ways", [card(f"v{k}", 60 + k * 362, 190 + k * 92, t, n, w=345, h=230, fill="blue" if k < 4 else "yellow", ghost=True) for k, (t, n) in enumerate(ways)]
        + [text("tt", 1010, 150, 830, "Each step removes one weakness", size=40, bold=True), chip("any", 60, 700, "steps 1 to 4: any shape of chip", fill="paper"), chip("ev", 60, 780, "step 5: even layers only", fill="paper"), stamp("g", 720, 815, f"1% target: {V['cells-1-fine']} cells become {V['cells-1-transform']}", fill="yellow")],
      [b("Step 1 is the simplest. It uses a very fine grid and builds everything again for each query. Step 2 takes the cheapest grid that still meets the target.", "tt", "v0", "v1", src="paper Table 4"),
       b("Step 3 keeps what does not change. Step 4 also starts from one stored map. Step 5 solves many small problems directly, but it needs even layers.", "v2", "v3", "v4", "any", "ev", src="paper Table 4"),
       b("At the 1 percent target the grid goes from 550,000 cells to 275, and it is still accurate enough.", "g", src=RUN)])

    e = {k: V[f"err-{k}"] for k in ("1-transform", "1-pinn", "0.1-transform", "0.1-pinn")}
    station("Accuracy", [
        text("h", 80, 140, 860, "W0, practice chip: worst error", size=38, bold=True),
        text("l1", 80, 235, 300, "Solver, 22 cells", size=30), bar("b1", 400, 220, 14, 70, "blue"), text("n1", 432, 232, 200, "0.16%", size=36, bold=True),
        text("l2", 80, 335, 300, "PINN, one network", size=30), bar("b2", 400, 320, 410, 70, "orange"), text("n2", 828, 332, 130, "4.8%", size=36, bold=True),
        text("l3", 80, 435, 300, "PINN, three parts", size=30), bar("b3", 400, 420, 31, 70, "orange"), text("n3", 449, 432, 200, "0.36%", size=36, bold=True),
        card("w", 80, 560, "What we learned", "The heat starts suddenly at a thin layer, and one smooth network cannot follow it. Three parts pass 1%, but not 0.1%", w=860, h=225, icon="bulb"),
        text("k", 1020, 140, 840, "W1, real chip: worst error", size=38, bold=True), text("k1", 1330, 210, 240, "1% target", size=30, color="muted", align="center"), text("k2", 1600, 210, 240, "0.1% target", size=30, color="muted", align="center"),
        card("s", 1020, 265, "Solver", "step 5", w=280, h=150, fill="blue"), card("s1", 1330, 265, e["1-transform"] + "%", w=240, h=150), card("s2", 1600, 265, e["0.1-transform"] + "%", w=240, h=150),
        card("p", 1020, 440, "PINN", "worst of 3", w=280, h=150, fill="orange"), card("p1", 1330, 440, e["1-pinn"] + "%", w=240, h=150), card("p2", 1600, 440, e["0.1-pinn"] + "%", w=240, h=150),
        stamp("m", 1090, 690, "On W1 both pass both targets", fill="yellow")],
      [b("First the practice chip, W0, where the exact answer is known. The solver passed. One network failed with 4.8 percent. Three connected networks passed the 1 percent target, but not 0.1 percent.", "h", "l1", "b1", "n1", "l2", "b2", "n2", "l3", "b3", "n3", "w", src="paper Sec. 5.1, Fig. 5"),
       b("On the real chip, both methods pass both targets. So the comparison is fair: both do the same job.", "k", "k1", "k2", "s", "s1", "s2", "p", "p1", "p2", "m", src="paper Table 6")])

    station("Training", [
        img("f", 60, 130, 1130, 620, "w1-training"), chip("n", 80, 790, "one line for each random start; here the color is the target", fill="paper"),
        card("a", 1230, 150, "1% target", f"400 to {V['steps-1-max']} steps, 14 to 17 s", w=610, h=150, fill="blue"), card("c", 1230, 325, "0.1% target", "30,000 steps, 14 min", w=610, h=150, fill="orange"),
        card("j", 1230, 500, f"{float(V['x-kj-1-one']):.1f} kJ against {V['x-kj-0.1-one']} kJ", "energy of one training", w=610, h=150, fill="yellow", icon="bolt"), card("g", 1230, 675, "3 of 3 passed", "at both targets", w=610, h=150, icon="check")],
      [b("This is the error during the training. For the 1 percent target the training stops after about 500 steps, in about 16 seconds. The stricter target needs 30,000 steps and 14 minutes.", "f", "n", "a", "c", src="paper Fig. 6, Table 5"),
       b("So the stricter network costs about 60 times more energy to train. All three trainings passed at both targets.", "j", "g", src="paper Table 5")])

    names = [("fine", "1 Fine grid"), ("matched", "2 Matched"), ("solver", "3 Reuse"), ("stored", "4 Stored map"), ("transform", "5 Direct")]
    J = {(t, k): v(f"J-{t}-{k}-n") for t in ("1", "0.1") for k, _ in names}
    station("Main result", [text("h", 90, 122, 1720, "How many queries until the PINN covers its training energy?", size=38, bold=True), text("h0", 90, 180, 600, "Step of the solver", size=30, color="muted"), text("h1", 760, 180, 500, "1% target", size=30, color="muted", align="center"), text("h2", 1310, 180, 500, "0.1% target", size=30, color="muted", align="center")]
        + sum([[card(f"s{k}", 90, 228 + k * 110, n, w=600, h=94, fill="blue"), card(f"x{k}", 760, 228 + k * 110, J["1", i], w=500, h=94, fill=NEVER.get(J["1", i], "yellow")), card(f"y{k}", 1310, 228 + k * 110, J["0.1", i], w=500, h=94, fill=NEVER.get(J["0.1", i], "yellow"))] for k, (i, n) in enumerate(names)], [])
        + [stamp("m", 380, 808, "The network did not change. Only the solver did", fill="yellow")],
      [b("This is the main result: how many queries the PINN needs to cover its training energy. Against the simplest solver it is 18 at the 1 percent target, and 1,000 at the stricter one.", "s0", "x0", "y0", src=RUN),
       b("In step 2 we only take away the extra accuracy, and the number jumps to 52,000 and 100,000. In step 3 the two queries cost almost the same at 1 percent, so we cannot tell.", "s1", "x1", "y1", "s2", "x2", "y2", src=RUN),
       b("Against steps 4 and 5 the PINN never covers its training energy. The network is the same in every row of a column. Only the solver changed.", "s3", "x3", "y3", "s4", "x4", "y4", "m", src=RUN)])

    station("Energy and time", [
        img("f", 60, 130, 1200, 640, "w1-ladder"), chip("n", 80, 800, "here the color is the target", fill="paper"),
        text("h", 1300, 150, 560, "Step 4, 0.1% target", size=38, bold=True),
        card("t", 1300, 215, "Time: the PINN is faster", f"{V['s-0.1-ep']} ms against {V['s-0.1-stored-ec']} ms", w=550, h=140), card("t2", 1300, 375, f"after {v('s-0.1-stored-n')} queries", w=550, h=100, fill="yellow"),
        card("j", 1300, 525, "Energy: the PINN is worse", f"{V['J-0.1-ep']} J against {V['J-0.1-stored-ec']} J", w=550, h=140), card("j2", 1300, 685, "never", w=550, h=100, fill="coral"), chip("g", 1300, 815, "because it also uses the GPU", fill="paper", icon="bolt")],
      [b("This is the same result as a figure. Left is energy and right is time. In both, a better solver moves the point up, and at step 5 it is never.", "f", "n", src="paper Fig. 7"),
       b("But energy and time do not always agree. At step 4 and the stricter target the PINN is faster, so in time there is a point. In energy there is none, because it also uses the graphics card.", "h", "t", "t2", "j", "j2", "g", src=RUN)])

    station("What we count", [
        text("h", 80, 140, 1760, "Break-even point against step 1, 1% target, in energy", size=38, bold=True),
        card("a", 80, 215, V["J-1-fine-n-attempts"], "only one training", w=400, h=170), card("c", 533, 215, V["J-1-fine-n"], "+ reference maps", w=400, h=170, fill="yellow"), card("g", 986, 215, V["J-1-fine-n-seeds"], "all three trainings counted", w=400, h=170), card("d", 1440, 215, V["J-1-fine-n-earlier"], "18, + the earlier run", w=400, h=170, fill="coral"),
        card("z", 80, 435, "If we also count the search for the cheapest query settings, on both sides", "1% target: the PINN is cheaper than step 2 from the first query. Against step 5 it is still never", w=1760, h=160),
        card("q", 80, 645, "What if a PINN query were free?", f"Against step 5 it would still need at least {v('J-1-bound')} queries at 1%, and {v('J-0.1-bound')} at 0.1%", w=1760, h=160, fill="orange", icon="question-mark"),
        ],
      [b("The number also depends on what we count. One training gives 16, and our number is 18. With the earlier run, where we learned the good settings, it is 6,000.", "h", "a", "c", "g", "d", src="paper Table 8"),
       b("If we also count the search for the cheapest query settings, the PINN is better than step 2 at 1 percent. Against step 5 it is still never.", "z", src="paper Sec. 5.3"),
       b("And a faster network alone does not solve it. Even if a query were free, the PINN would need at least 81,000 queries against step 5.", "q", src="paper Eq. 5, Table 7")])

    station("Short check", [
        card("a", 80, 150, "Yes or no", f"right in all {V['check-right']} cases that it answered", w=860, h=170, fill="yellow", icon="check"), card("o", 980, 150, f"{V['check-open']} more cases", "too close to call", w=860, h=170, icon="question-mark"),
        card("n1", 80, 370, "The number, 0.1% target", f"{V['check-0.1-low']} to {V['check-0.1-high']} times the measured one", w=860, h=170), card("n2", 980, 370, "The number, 1% target", f"{V['check-1-low']} to {V['check-1-high']} times the measured one", w=860, h=170, fill="coral"),
        card("e1", 80, 590, f"0.1%: check {V['cost-0.1-check']} kJ, trainings {V['cost-0.1-train']} kJ", "the check can save a lot of energy", w=860, h=170, icon="bolt"), card("e2", 980, 590, f"1%: check {V['cost-1-check']} kJ, trainings {V['cost-1-train']} kJ", "the training is so short that the check does not help", w=860, h=170, icon="bolt"),
        chip("w", 80, 805, "one chip and the same networks, so the 16 cases are not independent", fill="paper", icon="alert-triangle")],
      [b("Can we know the answer before the training? The short check said yes or no correctly in all 16 cases that it answered. In 2 more it was too close to call.", "a", "o", "w", src="paper Sec. 5.4"),
       b("The number of queries is harder. At 1 percent it was 25 to 34 times too high, because the check expected the full training and it stopped early.", "n1", "n2", src="paper Sec. 5.4"),
       b("When the training is long, the check can save a lot of energy. When it is short, it does not help.", "e1", "e2", src="paper Sec. 5.4")])

    hyp = [("1 Energy and time give different break-even points", "Supported", "yellow"), ("2 Search and failed trainings change the point", "Supported, with the earlier run", "yellow"), ("3 W1 breaks even in energy at 1%", "Only against steps 1 and 2", "paper"), ("4 A smaller error gives a later point", "Steps 1 and 2; reversed at step 3", "paper"),
           ("5 More moving heat sources: later", "Not tested", "panel"), ("6 CPU or GPU changes the point", "Open, only query times", "panel"), ("7 Prediction within a factor of 2", "Not supported: only at 0.1%", "coral"), ("8 PINN as the solver's first guess: earlier", "Not tested", "panel")]
    station("Hypotheses", [text("h", 80, 130, 1760, "Eight hypotheses, written down before the first W1 run", size=36, bold=True)]
        + sum([[card(f"q{k}", 80, 195 + k * 85, a, w=990, h=74), card(f"o{k}", 1100, 195 + k * 85, o, w=740, h=74, fill=f)] for k, (a, o, f) in enumerate(hyp)], []),
      [b("We wrote eight hypotheses before the first run on this chip. The first two are supported.", "o0", "o1", src="paper Table 9"),
       b("Numbers 3 and 4 depend on the solver step. Number 7 is not supported, because the predicted number was too high at 1 percent.", "o2", "o3", "o6", src="paper Table 9"),
       b("Number 6 is open, and numbers 5 and 8 were not tested.", "o4", "o5", "o7", src="paper Table 9")])

    station("Other studies", [
        text("h", 80, 140, 1760, "Break-even point in time, published studies and ours", size=38, bold=True),
        card("a", 80, 215, "One solver run: 3 s or more", "flows, chip cooling, our step 1", w=800, h=190, fill="blue", icon="clock"), card("a2", 1040, 215, "About 6 to about 3,000 queries", "for example 108 designs for a chip cooling PINN (Li et al., preprint)", w=800, h=190, fill="yellow"), arr("e", "a", "a2"),
        card("c", 80, 465, "One solver run: 0.04 s or less", "one fast flow solver, our steps 2 to 5", w=800, h=190, fill="blue", icon="bolt"), card("c2", 1040, 465, "Above 10,000 queries, or none", "for example 1.6 million (Zhang et al.)", w=800, h=190, fill="coral"), arr("f", "c", "c2"),
        stamp("s", 300, 750, "A PINN has a better chance where the solver stays slow", fill="yellow"), chip("nt", 1460, 758, "not tested by us yet", fill="paper")],
      [b("Our result fits with the published studies. Where one solver run is slow, the break-even point comes early. Where it is fast, it is very late or there is none.", "a", "e", "a2", "c", "f", "c2", src="paper Table 10"),
       b("So a PINN has a better chance where even a well-tuned solver stays slow. We have not tested such a problem yet.", "s", "nt", src="paper Sec. 6.1")])

    rules = [("1 Improve the solver first", "Coarsest grid that is accurate enough, and keep what does not change"), ("2 Measure one query of an untrained network", "Not cheaper than the solver? Do not train"), ("3 Divide the training cost by the cost of one solver query", "If you need fewer queries than this, do not train"), ("4 Then train", "Stop at the target, and count the failed trainings too")]
    station("Four rules", [text("h", 80, 135, 1760, "Before you train a PINN to replace a solver", size=38, bold=True)] + [card(f"r{k}", 80, 205 + k * 165, t, n, w=1760, h=142, fill="yellow" if k == 0 else "paper") for k, (t, n) in enumerate(rules)],
      [b("From these results we give four rules. First improve the solver. Then measure one query of an untrained network. If it is not cheaper, do not train.", "r0", "r1", src="paper Sec. 6.2"),
       b("Then divide the training cost by the cost of one solver query, to see the smallest useful number of queries. If both checks are good, train.", "r2", "r3", src="paper Sec. 6.2")])

    station("Limits and next", [
        text("h", 80, 140, 860, "Limits", size=38, bold=True), text("k", 980, 140, 860, "Next", size=38, bold=True),
        card("a", 80, 210, "One chip, one layout, one PC", "only the cooling changes", w=860, h=140, icon="cpu"), card("c", 80, 370, "Planned after an earlier run", "no point in time there; same 20 cooling pairs", w=860, h=140, icon="refresh"), card("d", 80, 530, "Three trainings per target", "so the paper gives 95% intervals", w=860, h=140, icon="brain"), card("e", 80, 690, "Counters inside the PC", "no meter at the wall, memory not read", w=860, h=140, icon="bolt"),
        card("n1", 980, 210, "A slow problem", "where even a well-tuned solver needs long", w=860, h=140, fill="yellow", icon="search"), card("n2", 980, 370, "A second PC and a wall meter", "to see how much depends on this machine", w=860, h=140, fill="yellow", icon="device-laptop"), card("n3", 980, 530, "Moving heat sources, warm start", "hypotheses 5 and 8", w=860, h=140, fill="yellow", icon="flag"), chip("pl", 980, 715, "planned, not done", fill="coral", icon="alert-triangle")],
      [b("Our limits: one chip and one PC. This run was planned after an earlier one on the same chip, which had no break-even point in time. And we read counters inside the PC, not a wall meter.", "a", "c", "d", "e", src="paper Sec. 6.3"),
       b("Next we want a problem where even a well-tuned solver is slow, a second PC with a wall meter, and the two hypotheses that are not tested.", "k", "n1", "n2", "n3", "pl", src="paper Sec. 7; Table 9")])

    station("The answer", [
        card("q", 80, 150, "When does a PINN cover the energy of its training?", "It depends on the solver that we compare it with", w=1760, h=170, fill="yellow", icon="flag"),
        card("a", 80, 380, f"{V['J-1-fine-n']} queries", "against the simplest solver, 1% target", w=780, h=190, fill="blue"), card("c", 1060, 380, "never", "against the fastest solver that we tested", w=780, h=190, fill="coral"), arr("e", "a", "c"), 
        text("h", 80, 620, 1760, "A break-even number needs three things beside it", size=38, bold=True, align="center"), card("d1", 80, 695, "The solver", w=540, h=120, fill="blue"), card("d2", 690, 695, "Its accuracy", w=540, h=120), card("d3", 1300, 695, "The counted costs", w=540, h=120, fill="orange")],
      [b("So when does a PINN cover the energy of its training? For the same network, the answer goes from 18 queries to never. It depends on the solver.", "q", "a", "e", "c", src=RUN),
       b("A break-even number should always come with the solver, its accuracy and the costs that are counted. As far as our search shows, no earlier study measured this with the same trained network.", "h", "d1", "d2", "d3", src="paper Sec. 7")])

    station("Backup: method", [img("a", 60, 125, 880, 765, "method-top"), img("c", 980, 125, 880, 660, "method-bottom"), chip("n", 1100, 815, "parts 1 to 4 on the left, part 5 on the right", fill="paper")],
      [b("This is the full diagram of the method from the paper. Parts 1 to 4 are on the left and part 5 is on the right.", src="paper Fig. 2")])

    cols = [(80, 300, "left"), (400, 170, "right"), (590, 200, "right"), (810, 200, "right"), (1030, 270, "right"), (1320, 260, "right"), (1600, 240, "right")]
    rows = [["", "Setup (J)", "Query (ms)", "Query (J)", "Energy, own", "Energy, both", "Time"]]
    for t, label in (("1", "1% target"), ("0.1", "0.1% target")):
        rows.append([label])
        rows += [[n] + [v(k) for k in (f"x-J-{t}-{i}-sc", f"s-{t}-{i}-ec", f"J-{t}-{i}-ec", f"J-{t}-{i}-n", f"B-{t}-{i}-n", f"s-{t}-{i}-n")] for i, n in names]
        rows.append(["PINN", v(f"x-sp-{t}"), v(f"s-{t}-ep"), v(f"J-{t}-ep"), "", "", ""])
    items = [text("top", 1030, 125, 810, "Break-even point (queries)", size=28, bold=True, align="center")]
    for r, row in enumerate(rows):
        items += [text(f"r{r}c{c}", cols[c][0], 165 + r * 45, cols[c][1] if len(row) > 1 else 600, s, size=27, bold=r == 0 or len(row) == 1 or c == 0, align=cols[c][2], **({"color": "muted"} if r == 0 else {})) for c, s in enumerate(row) if s]
    station("Backup: numbers", items + [text("n", 80, 850, 1760, "Own devices: what a method uses. Both: CPU and GPU for both methods. Cannot tell: the 95% interval also holds never.", size=25, color="muted")],
      [b("These are all measured costs and break-even points of the final run, for both targets.", src="paper Table 7")])


def scene():
    from PIL import Image
    pics = WORK / "img"
    pics.mkdir(parents=True, exist_ok=True)
    for name in ("chip-model", "chip-cooling", "w1-training", "w1-ladder"):
        subprocess.run(["pdftoppm", "-png", "-r", "400", "-singlefile", FIG / f"{name}.pdf", pics / name], check=True)
    with Image.open(FIG / "src/method-flow-preview.png") as im:  # 2400 x 3502; part 5 starts at 2150
        im.crop((0, 0, 2400, 2150)).save(pics / "method-top.png")
        im.crop((0, 2150, 2400, 3502)).save(pics / "method-bottom.png")
    stations()
    (WORK / "scene.json").write_text(json.dumps({"title": "results-deck", "stations": ST}, ensure_ascii=False, indent=1), "utf-8")
    print(len(ST), "slides,", sum(len(s["beats"]) for s in ST), "beats,", sum(len(x["say"].split()) for s in ST for x in s["beats"]), "words")


def finish():
    out, pptx = WORK / "out", HERE / "results-deck.pptx"
    # Poppins is not on most PCs. Segoe UI comes with Windows and is narrower, so the text still fits.
    with zipfile.ZipFile(out / "results-deck.pptx") as a, zipfile.ZipFile(pptx, "w", zipfile.ZIP_DEFLATED) as z:
        for n in a.namelist():
            data = a.read(n)
            if n.startswith("ppt/theme/"):
                data = data.replace(b'typeface="Poppins"', b'typeface="Segoe UI"')
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", n):  # each slide pushes in from the right, like the camera of the videos
                at = data.find(b"<p:timing") if b"<p:timing" in data else data.find(b"</p:sld>")
                data = data[:at] + b'<p:transition spd="med"><p:push dir="l"/></p:transition>' + data[at:]
            if n == "docProps/core.xml":
                data = data.replace(b"<dc:title>results-deck<", f"<dc:title>{TITLE}<".encode())
            z.writestr(n, data)
    shutil.copy(out / "script.md", HERE / "speaker-notes.md")
    ps = f"$p=New-Object -ComObject PowerPoint.Application; $d=$p.Presentations.Open('{pptx}',-1,0,0); $d.SaveAs('{HERE / 'results-deck.pdf'}',32); " \
         "foreach($s in $d.Slides){\"$($s.SlideIndex): $(@($s.TimeLine.MainSequence|?{$_.Timing.TriggerType -eq 1}).Count) clicks\"}; $d.Close(); if($p.Presentations.Count -eq 0){$p.Quit()}"
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


if __name__ == "__main__":
    {"scene": scene, "finish": finish}[sys.argv[1]]()
