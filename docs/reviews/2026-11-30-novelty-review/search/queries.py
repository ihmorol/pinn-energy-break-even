"""Server-side queries for the novelty review (v1, 2026-11-30). The local filter in screen.py is applied afterwards."""

# Semantic Scholar bulk search syntax: | OR, + AND, "phrase", ( ) grouping.
M = ('("physics-informed" | "physics informed" | PINN | PINNs | "neural operator" | "neural operators" | DeepONet '
     '| FNO | "operator learning" | "neural network" | "neural networks" | "deep learning" | "machine learning" '
     '| surrogate | surrogates)')
PI = '("physics-informed" | "physics informed" | PINN | PINNs | "physics-constrained")'
P = ('("partial differential equation" | "partial differential equations" | PDE | PDEs | "finite element" '
     '| "finite difference" | "finite volume" | CFD)')
C = ('("finite element" | "finite difference" | "finite volume" | FEM | "classical solver" | "classical solvers" '
     '| "numerical solver" | "numerical solvers" | "traditional solver" | "traditional solvers" | "conventional solver" '
     '| "conventional solvers" | "numerical methods" | "numerical method")')
DEC = ('("decision framework" | "decision-making" | "when to use" | "solver selection" | "method selection" '
       '| guideline | guidelines | "practical guidance" | "cost-benefit" | "cost benefit" | "break-even" | breakeven '
       '| amortization | amortized | "pay off" | "pays off" | "worth")')
PRED = ('("a priori" | "cost model" | "cost prediction" | "performance model" | "performance prediction" '
        '| "scaling law" | "scaling laws" | "cost estimate" | "computational budget" | "predict the cost" '
        '| "training cost" | "break-even")')
WARM = ('("initial guess" | "warm start" | "warm-start" | "warm starting" | preconditioner | preconditioning '
        '| "hybrid solver" | "hybrid iterative" | "hybrid numerical")')
IT = ('("iterative solver" | "iterative solvers" | "iterative method" | multigrid | Krylov | "conjugate gradient" '
      '| GMRES | "linear solver" | "linear system" | Newton)')
BENCH = '(benchmark | benchmarks | benchmarking | "comparative study" | "systematic comparison" | "fair comparison" | comparison)'
COST = '(cost | runtime | "computational time" | efficiency | "wall-clock" | speed | speedup | energy)'

SEMANTIC_SCHOLAR = {
    "S2-DEC": f"{M} + {P} + {DEC}",
    "S2-PRED": f"{M} + {P} + {PRED} + {C}",
    "S2-WARM": f"{M} + {WARM} + {IT}",
    "S2-BENCH": f"{PI} + {BENCH} + {C} + {COST}",
}

# arXiv API syntax (abs: abstract field).
AM = ('(abs:"physics-informed" OR abs:"physics informed" OR abs:PINN OR abs:PINNs OR abs:"neural operator" '
      'OR abs:DeepONet OR abs:FNO OR abs:"operator learning" OR abs:"neural network" OR abs:"deep learning" '
      'OR abs:"machine learning" OR abs:surrogate)')
API = '(abs:"physics-informed" OR abs:"physics informed" OR abs:PINN OR abs:PINNs)'
AP = '(abs:"partial differential" OR abs:PDE OR abs:PDEs OR abs:"finite element" OR abs:"finite difference" OR abs:CFD)'
AC = ('(abs:"finite element" OR abs:"finite difference" OR abs:"finite volume" OR abs:FEM OR abs:"classical solver" '
      'OR abs:"numerical solver" OR abs:"traditional solver" OR abs:"conventional solver" OR abs:"numerical methods")')
ADEC = ('(abs:"decision framework" OR abs:"when to use" OR abs:"solver selection" OR abs:"method selection" '
        'OR abs:guidelines OR abs:"cost-benefit" OR abs:"break-even" OR abs:breakeven OR abs:amortization '
        'OR abs:amortized OR abs:"pay off" OR abs:"pays off")')
APRED = ('(abs:"a priori" OR abs:"cost model" OR abs:"cost prediction" OR abs:"performance model" '
         'OR abs:"performance prediction" OR abs:"scaling law" OR abs:"scaling laws" OR abs:"training cost" '
         'OR abs:"break-even")')
AWARM = ('(abs:"initial guess" OR abs:"warm start" OR abs:"warm-start" OR abs:preconditioner OR abs:"hybrid solver" '
         'OR abs:"hybrid iterative")')
AIT = ('(abs:"iterative solver" OR abs:"iterative method" OR abs:multigrid OR abs:Krylov OR abs:"conjugate gradient" '
       'OR abs:GMRES OR abs:"linear solver" OR abs:"linear system")')
ABENCH = '(abs:benchmark OR abs:benchmarking OR abs:"comparative study" OR abs:"fair comparison" OR abs:comparison)'
ACOST = '(abs:cost OR abs:runtime OR abs:"computational time" OR abs:efficiency OR abs:"wall-clock" OR abs:speedup OR abs:energy)'
AE = ('(abs:"energy consumption" OR abs:"energy efficiency" OR abs:"energy usage" OR abs:"power consumption" '
      'OR abs:"carbon footprint" OR abs:joules OR abs:"break-even" OR abs:breakeven OR abs:amortized '
      'OR abs:amortization OR abs:"training cost")')

ARXIV = {
    "AX-DEC": (f"{AM} AND {AP} AND {ADEC}", "201701010000", "202611302359"),
    "AX-PRED": (f"{AM} AND {AP} AND {APRED} AND {AC}", "201701010000", "202611302359"),
    "AX-WARM": (f"{AM} AND {AWARM} AND {AIT}", "201701010000", "202611302359"),
    "AX-BENCH": (f"{API} AND {ABENCH} AND {AC} AND {ACOST}", "201701010000", "202611302359"),
    "AX-NEW": (f"{AM} AND {AP} AND {AE}", "202611230000", "202611302359"),
}

# Forward citation targets (OpenAlex).
CHASE = {
    "huang2026": "10.48550/arxiv.2610.32911",
    "zhang2026": "10.48550/arxiv.2605.15399",
    "li2026": "10.48550/arxiv.2611.10666",
    "winkler2026arxiv": "10.48550/arxiv.2607.23667",
    "winkler2026jocs": "10.1016/j.jocs.2026.103075",
    "sun2026": "10.48550/arxiv.2607.17318",
    "mcgreivyhakim2024": "10.1038/s42256-024-00897-5",
    "grossmann2024": "10.1093/imamat/hxae011",
}

# OpenAlex title_and_abstract.search syntax; plurals written out (no stemming inside combined boolean queries).
OM = ('("physics-informed" OR "physics informed" OR PINN OR PINNs OR "neural operator" OR "neural operators" OR DeepONet '
      'OR FNO OR "operator learning" OR "neural network" OR "neural networks" OR "deep learning" OR "machine learning")')
OPI = '("physics-informed" OR "physics informed" OR PINN OR PINNs)'
OP = ('("partial differential equation" OR "partial differential equations" OR PDE OR PDEs OR "finite element" '
      'OR "finite difference" OR "finite volume")')
OC = ('("finite element" OR "finite difference" OR "finite volume" OR FEM OR "classical solver" OR "classical solvers" '
      'OR "numerical solver" OR "numerical solvers" OR "traditional solver" OR "conventional solver" OR "numerical methods")')
ODEC = ('("decision framework" OR "when to use" OR "solver selection" OR "method selection" OR guidelines '
        'OR "cost-benefit" OR "break-even" OR breakeven OR amortization OR amortized OR "pay off" OR "pays off")')
OPRED = ('("a priori" OR "cost model" OR "cost prediction" OR "performance model" OR "performance prediction" '
         'OR "scaling law" OR "scaling laws" OR "training cost" OR "break-even")')
OWARM = '("initial guess" OR "warm start" OR "warm-start" OR preconditioner OR "hybrid solver" OR "hybrid iterative")'
OIT = ('("iterative solver" OR "iterative solvers" OR "iterative method" OR multigrid OR Krylov OR "conjugate gradient" '
       'OR GMRES OR "linear solver" OR "linear system")')
OBENCH = '(benchmark OR benchmarking OR "comparative study" OR "fair comparison" OR comparison)'
OCOST = '(cost OR runtime OR "computational time" OR efficiency OR "wall-clock" OR speedup OR energy)'

OPENALEX = {
    "OA-DEC": f"{OM} AND {OP} AND {ODEC}",
    "OA-PRED": f"{OM} AND {OP} AND {OPRED} AND {OC}",
    "OA-WARM": f"{OM} AND {OWARM} AND {OIT}",
    "OA-BENCH": f"{OPI} AND {OBENCH} AND {OC} AND {OCOST}",
}
