"""Exhaustively compare edge avoidance in all three-node directed graphs."""
import importlib.util
import itertools
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location('dom', Path(__file__).with_name('dominance-reduce.py'))
dom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dom)
nodes = [None, 1, 2]
possible = list(itertools.product(nodes, repeat=2))
queries = 0
for mask in range(1 << len(possible)):
    adjacency = {n: [] for n in nodes}
    parents = {n: [] for n in nodes}
    for i, (a, b) in enumerate(possible):
        if mask & (1 << i):
            adjacency[a].append(b)
            parents[b].append(a)
    for edge in possible:
        forward = dom.reachable(adjacency, None, edge)
        for target in nodes:
            assert (target in forward) == dom.reverse_reaches_entry(parents, target, edge)
            queries += 1
print(json.dumps(dict(graphs=1 << len(possible), edge_target_queries=queries, passed=True)))
