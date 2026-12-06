"""Reduce replayed edge certificates using source-CFG edge dominance.

Every core branch edge is retained. A different edge may be omitted only when
every entry-to-core-block route crosses it. The complete certificate remains
available for the independent scalar replay; this graph implication concerns
only the smaller sufficient conjunction used by the frontier search.
"""
import argparse
import hashlib
import json
import re
from collections import deque
from pathlib import Path


def reachable(adjacency, start, blocked):
    seen = {start}
    todo = [start]
    while todo:
        node = todo.pop()
        for target in adjacency.get(node, ()):
            if (node, target) != blocked and target not in seen:
                seen.add(target)
                todo.append(target)
    return seen


def reverse_reaches_entry(parents, start, blocked):
    seen = {start}
    todo = deque([start])
    while todo:
        node = todo.popleft()
        if node is None:
            return True
        for parent in parents.get(node, ()):
            if (parent, node) != blocked and parent not in seen:
                seen.add(parent)
                todo.append(parent)
    return False


def main():
    parser = argparse.ArgumentParser()
    for name in ['source', 'evidence', 'output', 'checks']:
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(args.source.read_text())
    adjacency = {None if k == 'null' else int(k):
                 sorted({int(x) for line in lines for x in re.findall(r'label %(\d+)', line)})
                 for k, lines in source['blocks'].items()}
    parents = {node: [] for node in adjacency}
    for node, targets in adjacency.items():
        for target in targets:
            parents[target].append(node)
    unique = {}
    for row in json.loads(args.evidence.read_text())['candidates']:
        for record in row['iterations']:
            c = record.get('constraints', {})
            if c.get('status') == 'unsat':
                unique.setdefault(json.dumps(c['excluded_edge_conjunction']), c)
    wanted = {}
    for c in unique.values():
        fixed = {(b['block'], b['target']) for b in c['core']}
        for edge in map(tuple, c['excluded_edge_conjunction']):
            assert edge[1] in adjacency[edge[0]]
            if edge not in fixed:
                wanted.setdefault(edge, set()).update(b['block'] for b in c['core'])
    dominates = {}
    checks = []
    for edge, targets in wanted.items():
        seen = reachable(adjacency, None, edge)
        unreachable = targets - seen
        # Separate reverse traversal checks the graph implication.
        for target in unreachable:
            assert not reverse_reaches_entry(parents, target, edge)
        dominates[edge] = unreachable
        if unreachable:
            checks.append(dict(edge=edge, core_blocks=sorted(unreachable)))
    records = []
    original = reduced = changed = 0
    for c in unique.values():
        fixed = {(b['block'], b['target']) for b in c['core']}
        core_blocks = {b['block'] for b in c['core']}
        edges = [e for e in c['excluded_edge_conjunction']
                 if tuple(e) in fixed or not (dominates[tuple(e)] & core_blocks)]
        original += len(c['excluded_edge_conjunction'])
        reduced += len(edges)
        changed += edges != c['excluded_edge_conjunction']
        records.append(dict(constraints=dict(c, excluded_edge_conjunction=edges),
                            original_edge_conjunction=c['excluded_edge_conjunction']))
    args.output.write_text(json.dumps(dict(candidates=[dict(iterations=records)]), indent=2)+'\n')
    result = dict(source_sha256=hashlib.sha256(args.source.read_bytes()).hexdigest(),
                  certificates=len(records), changed=changed, original_edges=original,
                  reduced_edges=reduced, checked_implications=checks,
                  rule='omitted edge dominates a retained core branch source')
    args.checks.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ['checked_implications', 'source_sha256']}))


if __name__ == '__main__':
    main()
