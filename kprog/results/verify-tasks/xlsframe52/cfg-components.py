"""Compute CFG components used to check single-execution SSA definitions."""
import argparse
import hashlib
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--source", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
blocks = json.loads(args.source.read_text())["blocks"]
successors = {node: {str(target) for line in lines
                    for target in re.findall(r"label %(\d+)", line)}
              for node, lines in blocks.items()}
parents = {node: [] for node in blocks}
for node, targets in successors.items():
    for target in targets:
        parents[target].append(node)
seen = set()
order = []
for root in blocks:
    stack = [(root, False)]
    while stack:
        node, done = stack.pop()
        if done:
            order.append(node)
        elif node not in seen:
            seen.add(node)
            stack.append((node, True))
            stack.extend((target, False) for target in successors[node] if target not in seen)
components = {}
sizes = []
for root in reversed(order):
    if root in components:
        continue
    component = len(sizes)
    stack = [root]
    size = 0
    while stack:
        node = stack.pop()
        if node not in components:
            components[node] = component
            size += 1
            stack.extend(parents[node])
    sizes.append(size)
result = dict(component=components, sizes=sizes,
              source_sha256=hashlib.sha256(args.source.read_bytes()).hexdigest())
args.output.write_text(json.dumps(result))
print(json.dumps(dict(blocks=len(blocks), components=len(sizes), largest=max(sizes))))
