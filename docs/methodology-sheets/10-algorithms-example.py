"""Worked example of 10-algorithms-explained.html, run through the project code (crossover.py). The numbers are made up.

Run from the repository root: PYTHONPATH=src python docs/methodology-sheets/10-algorithms-example.py
"""

import numpy as np
from pinn_energy_break_even import crossover as c
att, pp = np.array([5000., 6000., 7000.]), 2 / 3
sP = c.expected_setup(10000, att, pp); sC = np.array([990., 1010.])
eP = np.array([2.0, 2.1, 1.9, 2.0, 2.0]); eC = np.array([6.0, 6.1, 5.9, 6.0, 6.0]); pos = np.arange(5)
print("S_P", sP, sP.mean(), "drift", c.drift(eP, pos), c.drift(eC, pos))
def run(tag, sP, eP, sC, eC, Nmax):
    n = c.n_star(sP.mean(), eP.mean(), sC.mean(), eC.mean())
    i = c.interval({"s_p": sP, "e_p": eP, "s_c": sC, "e_c": eC}, 9999, .95, 1)
    print(f"{tag}: N*={n} lo={i['lo']} hi={i['hi']} q={i['frac_none']:.4f} -> {c.outcome(n, i['lo'], i['hi'], i['frac_none'], Nmax, .95)}")
run("A base, Nmax 40000", sP, eP, sC, eC, 40000)
run("B base, Nmax 3000", sP, eP, sC, eC, 3000)
run("C PINN query dearer", sP, eC, sC, eP, 40000)
run("D close and noisy", sP, np.array([5.0, 6.5, 5.5, 7.0, 5.5]), sC, eC, 40000)
run("E cheap PINN setup", np.array([500., 600., 700.]), eP, sC, eC, 40000)
print("reverse, PINN setup 600 query 6, classical setup 1000 query 2:", c.n_star(1000, 2, 600, 6))
print("drifting blocks", c.drift(np.array([2.0, 2.2, 2.4, 2.6, 2.8]), pos))
rng = np.random.default_rng(3)
for _ in range(3):
    a, p, s, q = rng.choice(sP, 3), rng.choice(eP, 5), rng.choice(sC, 2), rng.choice(eC, 5)
    print("draw S_P", a, "e_P", p, "S_C", s, "e_C", q, "means", a.mean().round(1), p.mean().round(3), s.mean(), q.mean().round(3), "N*", round((a.mean() - s.mean()) / (q.mean() - p.mean())))
