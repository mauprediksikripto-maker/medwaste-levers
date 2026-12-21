import sys, json, glob, os, numpy as np
sys.path.insert(0, "synthetic")
import sim3
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

def ref_cost(D, nodes, secs):
    # nodes: list of facility indices (0-based); matrix index = f+1, depot 0
    idx = [0] + [f + 1 for f in nodes]
    M = (np.round(D[np.ix_(idx, idx)] * 1000)).astype(int)
    m = pywrapcp.RoutingIndexManager(len(idx), 1, 0)
    r = pywrapcp.RoutingModel(m)
    cb = r.RegisterTransitCallback(lambda a, b: int(M[m.IndexToNode(a), m.IndexToNode(b)]))
    r.SetArcCostEvaluatorOfAllVehicles(cb)
    p = pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    p.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.seconds = secs
    s = r.SolveWithParameters(p)
    return s.ObjectiveValue() / 1000.0

def ours(D, nodes):
    # same construction as the simulator: cheapest insertion, then 2-opt
    t = []
    for f in nodes:
        c, pos = sim3.best_insert(D, t, f); t.insert(pos, f)
    t = sim3.two_opt(D, t)
    return sim3.tour_cost(D, t)

rows = []
rng = np.random.default_rng(0)
# real districts: full tour and random 17-stop subsets
for d in sorted([p for p in glob.glob("real_networks/data/*/instance_osm.json") if not p.split("/")[-2].endswith("_mix")]):
    name = d.split("/")[-2]
    J = json.load(open(d)); D = sim3.dist_matrix(dict(D=np.array(J["D_km"])))
    N = D.shape[0] - 1
    for kind, nodes in [("full", list(range(N)))] + [("sub17", sorted(rng.choice(N, min(17, N), replace=False).tolist())) for _ in range(2)]:
        a = ours(D, nodes); b = ref_cost(D, nodes, 4 if kind == "full" else 2)
        rows.append(("real", name, kind, len(nodes), a, b))
# synthetic: full 50 and 17-stop subsets
for geo in ("R", "C"):
    for seed in range(4):
        inst = sim3.make_instance(700 + seed, 50, geo, 0.0); D = sim3.dist_matrix(inst)
        for kind, nodes in [("full", list(range(50)))] + [("sub17", sorted(rng.choice(50, 17, replace=False).tolist())) for _ in range(2)]:
            a = ours(D, nodes); b = ref_cost(D, nodes, 4 if kind == "full" else 2)
            rows.append(("syn", f"{geo}{seed}", kind, len(nodes), a, b))
g = lambda r: (r[4] / r[5] - 1) * 100
for src in ("real", "syn"):
    for kind in ("full", "sub17"):
        x = np.array([g(r) for r in rows if r[0] == src and r[2] == kind])
        print(src, kind, "n=%d mean=%.2f%% median=%.2f%% max=%.2f%% min=%.2f%%" % (len(x), x.mean(), np.median(x), x.max(), x.min()))
